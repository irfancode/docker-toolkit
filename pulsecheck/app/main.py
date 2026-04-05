import os
import json
import time
import threading
import logging
import socket
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request
import psutil
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('pulsecheck')

app = Flask(__name__)

CHECKS = {
    'http': [
        {'name': 'Google DNS', 'url': 'https://dns.google', 'status': 'unknown', 'latency': 0, 'last_check': ''},
        {'name': 'Cloudflare', 'url': 'https://cloudflare.com', 'status': 'unknown', 'latency': 0, 'last_check': ''},
    ],
    'tcp': [
        {'name': 'DNS (53)', 'host': '8.8.8.8', 'port': 53, 'status': 'unknown', 'latency': 0, 'last_check': ''},
    ]
}

UI_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>PulseCheck - Infrastructure Monitor</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0a0a1a; color: #e1e4e8; }
        .header { background: #111128; padding: 20px 30px; border-bottom: 1px solid #2a2a4a; }
        .header h1 { color: #ff6b6b; }
        .container { padding: 30px; }
        .system-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .system-card { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; }
        .system-card h3 { color: #8b949e; font-size: 0.85em; margin-bottom: 10px; }
        .system-card .value { font-size: 2em; font-weight: bold; }
        .system-card .bar { height: 6px; background: #2a2a4a; border-radius: 3px; margin-top: 10px; overflow: hidden; }
        .system-card .bar-fill { height: 100%; border-radius: 3px; transition: width 0.5s; }
        .section { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .section h2 { color: #ff6b6b; margin-bottom: 15px; font-size: 1.1em; }
        .check-item { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; border-bottom: 1px solid #2a2a4a; }
        .check-item:last-child { border: none; }
        .check-name { font-weight: 500; }
        .check-status { display: flex; align-items: center; gap: 8px; }
        .dot { width: 10px; height: 10px; border-radius: 50%; }
        .dot-up { background: #3fb950; }
        .dot-down { background: #f85149; }
        .dot-unknown { background: #8b949e; }
        .latency { color: #8b949e; font-size: 0.9em; }
        .add-check { margin-top: 15px; }
        .add-check input { background: #0a0a1a; border: 1px solid #2a2a4a; color: #e1e4e8; padding: 8px 12px; border-radius: 6px; margin-right: 10px; }
        .add-check button { background: #ff6b6b; color: #000; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
    </style>
</head>
<body>
    <div class="header"><h1>PulseCheck</h1><p>Infrastructure & Service Health Monitor</p></div>
    <div class="container">
        <div class="system-grid" id="system"></div>
        <div class="section">
            <h2>HTTP Checks</h2>
            <div id="http-checks"></div>
            <div class="add-check">
                <input type="text" id="new-url" placeholder="https://example.com">
                <input type="text" id="new-name" placeholder="Service name">
                <button onclick="addCheck()">Add Check</button>
            </div>
        </div>
        <div class="section">
            <h2>TCP Checks</h2>
            <div id="tcp-checks"></div>
        </div>
    </div>
    <script>
        async function refresh() {
            const res = await fetch('/api/status');
            const data = await res.json();
            const cpuColor = data.system.cpu > 80 ? '#f85149' : data.system.cpu > 60 ? '#d29922' : '#3fb950';
            const memColor = data.system.memory > 80 ? '#f85149' : data.system.memory > 60 ? '#d29922' : '#3fb950';
            document.getElementById('system').innerHTML = `
                <div class="system-card"><h3>CPU Usage</h3><div class="value" style="color:${cpuColor}">${data.system.cpu}%</div><div class="bar"><div class="bar-fill" style="width:${data.system.cpu}%;background:${cpuColor}"></div></div></div>
                <div class="system-card"><h3>Memory</h3><div class="value" style="color:${memColor}">${data.system.memory}%</div><div class="bar"><div class="bar-fill" style="width:${data.system.memory}%;background:${memColor}"></div></div></div>
                <div class="system-card"><h3>Disk</h3><div class="value">${data.system.disk}%</div><div class="bar"><div class="bar-fill" style="width:${data.system.disk}%;background:#3fb950"></div></div></div>
                <div class="system-card"><h3>Uptime</h3><div class="value" style="font-size:1.3em">${data.system.uptime}</div></div>
            `;
            const dotClass = (s) => s === 'up' ? 'dot-up' : s === 'down' ? 'dot-down' : 'dot-unknown';
            document.getElementById('http-checks').innerHTML = data.http_checks.map(c =>
                '<div class="check-item"><span class="check-name">'+c.name+'</span><div class="check-status"><span class="latency">'+c.latency+'ms</span><span class="dot '+dotClass(c.status)+'"></span><span>'+c.status.toUpperCase()+'</span></div></div>'
            ).join('');
            document.getElementById('tcp-checks').innerHTML = data.tcp_checks.map(c =>
                '<div class="check-item"><span class="check-name">'+c.name+'</span><div class="check-status"><span class="latency">'+c.latency+'ms</span><span class="dot '+dotClass(c.status)+'"></span><span>'+c.status.toUpperCase()+'</span></div></div>'
            ).join('');
        }
        async function addCheck() {
            const url = document.getElementById('new-url').value;
            const name = document.getElementById('new-name').value || url;
            if(!url) return;
            await fetch('/api/checks/http', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({name,url})});
            document.getElementById('new-url').value = '';
            document.getElementById('new-name').value = '';
            refresh();
        }
        refresh();
        setInterval(refresh, 30000);
    </script>
</body>
</html>
'''

def run_checks():
    while True:
        for check in CHECKS['http']:
            try:
                start = time.time()
                r = requests.get(check['url'], timeout=10)
                check['latency'] = int((time.time() - start) * 1000)
                check['status'] = 'up' if r.status_code < 400 else 'down'
            except:
                check['status'] = 'down'
                check['latency'] = 0
            check['last_check'] = datetime.utcnow().strftime('%H:%M:%S')

        for check in CHECKS['tcp']:
            try:
                start = time.time()
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5)
                s.connect((check['host'], check['port']))
                s.close()
                check['latency'] = int((time.time() - start) * 1000)
                check['status'] = 'up'
            except:
                check['status'] = 'down'
                check['latency'] = 0
            check['last_check'] = datetime.utcnow().strftime('%H:%M:%S')

        time.sleep(30)

@app.route('/')
def index():
    return render_template_string(UI_HTML)

@app.route('/api/status')
def status():
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    uptime_seconds = time.time() - psutil.boot_time()
    hours = int(uptime_seconds // 3600)
    mins = int((uptime_seconds % 3600) // 60)

    return jsonify({
        'system': {
            'cpu': cpu,
            'memory': memory,
            'disk': disk,
            'uptime': f'{hours}h {mins}m'
        },
        'http_checks': CHECKS['http'],
        'tcp_checks': CHECKS['tcp']
    })

@app.route('/api/checks/http', methods=['POST'])
def add_http_check():
    data = request.json
    CHECKS['http'].append({
        'name': data.get('name', data.get('url')),
        'url': data.get('url'),
        'status': 'unknown',
        'latency': 0,
        'last_check': ''
    })
    return jsonify({'status': 'ok'})

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})

if __name__ == '__main__':
    checker = threading.Thread(target=run_checks, daemon=True)
    checker.start()
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
