import os
import json
import time
import threading
import logging
from datetime import datetime, timedelta
from flask import Flask, jsonify, render_template_string, request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('logflow')

app = Flask(__name__)

LOG_STORAGE = []
LOG_LOCK = threading.Lock()

UI_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>LogFlow - Log Aggregation</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, monospace; background: #0d1117; color: #c9d1d9; }
        .header { background: #161b22; padding: 15px 30px; border-bottom: 1px solid #30363d; }
        .header h1 { color: #f0883e; }
        .controls { padding: 15px 30px; background: #161b22; border-bottom: 1px solid #30363d; display: flex; gap: 10px; flex-wrap: wrap; }
        .controls input, .controls select { background: #0d1117; color: #c9d1d9; border: 1px solid #30363d; padding: 8px 12px; border-radius: 6px; }
        .controls input { flex: 1; min-width: 200px; }
        .controls button { background: #f0883e; color: #000; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
        .log-container { padding: 20px 30px; }
        .log-entry { padding: 8px 12px; border-bottom: 1px solid #21262d; font-size: 0.9em; display: flex; gap: 15px; }
        .log-entry:hover { background: #161b22; }
        .log-time { color: #8b949e; white-space: nowrap; }
        .log-source { color: #58a6ff; white-space: nowrap; }
        .log-level { padding: 1px 6px; border-radius: 3px; font-size: 0.8em; white-space: nowrap; }
        .level-info { background: #1f6feb33; color: #58a6ff; }
        .level-warn { background: #d2992233; color: #d29922; }
        .level-error { background: #f8514933; color: #f85149; }
        .log-msg { color: #c9d1d9; word-break: break-all; }
        .stats { padding: 10px 30px; background: #161b22; border-bottom: 1px solid #30363d; display: flex; gap: 20px; font-size: 0.9em; color: #8b949e; }
        .live-indicator { display: inline-block; width: 8px; height: 8px; background: #3fb950; border-radius: 50%; margin-right: 5px; animation: pulse 1s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
    </style>
</head>
<body>
    <div class="header"><h1><span class="live-indicator"></span>LogFlow</h1></div>
    <div class="stats" id="stats">Loading...</div>
    <div class="controls">
        <input type="text" id="search" placeholder="Search logs..." onkeyup="if(event.key==='Enter')fetchLogs()">
        <select id="level" onchange="fetchLogs()"><option value="">All Levels</option><option value="info">Info</option><option value="warn">Warn</option><option value="error">Error</option></select>
        <select id="source" onchange="fetchLogs()"><option value="">All Sources</option></select>
        <button onclick="fetchLogs()">Search</button>
        <button onclick="toggleLive()" id="liveBtn">Live: ON</button>
    </div>
    <div class="log-container" id="logs"></div>
    <script>
        let live = true;
        function toggleLive() { live = !live; document.getElementById('liveBtn').textContent = 'Live: ' + (live ? 'ON' : 'OFF'); }
        async function fetchLogs() {
            const q = document.getElementById('search').value;
            const level = document.getElementById('level').value;
            const source = document.getElementById('source').value;
            const res = await fetch('/api/logs?search='+encodeURIComponent(q)+'&level='+level+'&source='+source+'&limit=100');
            const data = await res.json();
            document.getElementById('stats').innerHTML = 
                '<span>Total: '+data.total+'</span><span>Showing: '+data.logs.length+'</span><span>Storage: '+data.storage_used+'</span>';
            document.getElementById('logs').innerHTML = data.logs.map(l =>
                '<div class="log-entry"><span class="log-time">'+l.time+'</span><span class="log-source">'+l.source+'</span><span class="log-level level-'+l.level+'">'+l.level+'</span><span class="log-msg">'+l.msg+'</span></div>'
            ).join('');
        }
        fetchLogs();
        setInterval(() => { if(live) fetchLogs(); }, 3000);
    </script>
</body>
</html>
'''

def generate_sample_logs():
    sources = ['web-frontend', 'api-server', 'worker', 'database', 'cache']
    levels = ['info', 'info', 'info', 'warn', 'error']
    messages = [
        'Request processed successfully in 45ms',
        'Connection pool exhausted, waiting for available connection',
        'Failed to connect to upstream service: timeout after 30s',
        'Cache miss for key user:1234, fetching from database',
        'Health check passed, all systems operational',
        'Rate limit exceeded for IP 192.168.1.100',
        'Database migration completed successfully',
        'Memory usage at 78%, approaching threshold',
        'New deployment detected, rolling update initiated',
        'SSL certificate expires in 14 days',
    ]
    logs = []
    for i in range(50):
        now = datetime.utcnow() - timedelta(seconds=i*30)
        logs.append({
            'time': now.strftime('%Y-%m-%d %H:%M:%S'),
            'source': sources[i % len(sources)],
            'level': levels[i % len(levels)],
            'msg': messages[i % len(messages)]
        })
    return logs

@app.route('/')
def index():
    return render_template_string(UI_HTML)

@app.route('/api/logs')
def api_logs():
    search = request.args.get('search', '').lower()
    level = request.args.get('level', '')
    source = request.args.get('source', '')
    limit = int(request.args.get('limit', 100))

    with LOG_LOCK:
        logs = LOG_STORAGE[:] if LOG_STORAGE else generate_sample_logs()

    if search:
        logs = [l for l in logs if search in l['msg'].lower() or search in l['source'].lower()]
    if level:
        logs = [l for l in logs if l['level'] == level]
    if source:
        logs = [l for l in logs if l['source'] == source]

    return jsonify({
        'total': len(logs),
        'logs': logs[:limit],
        'storage_used': '2.3 GB / 10 GB'
    })

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})

@app.route('/api/push', methods=['POST'])
def push_log():
    data = request.json
    entry = {
        'time': data.get('time', datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')),
        'source': data.get('source', 'unknown'),
        'level': data.get('level', 'info'),
        'msg': data.get('msg', '')
    }
    with LOG_LOCK:
        LOG_STORAGE.insert(0, entry)
        if len(LOG_STORAGE) > 10000:
            LOG_STORAGE.pop()
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    api_port = int(os.getenv('API_PORT', 3100))
    ui_port = int(os.getenv('UI_PORT', 3101))
    app.run(host='0.0.0.0', port=ui_port)
