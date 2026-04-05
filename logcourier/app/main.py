import os
import json
import threading
import logging
import time
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('logcourier')

app = Flask(__name__)

OUTPUTS = []
STATS = {'received': 0, 'forwarded': 0, 'dropped': 0, 'errors': 0}

UI_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>LogCourier - Log Forwarder</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0a0a1a; color: #e1e4e8; }
        .header { background: #111128; padding: 20px 30px; border-bottom: 1px solid #2a2a4a; }
        .header h1 { color: #79c0ff; }
        .container { padding: 30px; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .stat { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; text-align: center; }
        .stat .value { font-size: 2em; font-weight: bold; color: #79c0ff; }
        .stat .label { color: #8b949e; font-size: 0.85em; margin-top: 5px; }
        .section { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .section h2 { color: #79c0ff; margin-bottom: 15px; font-size: 1.1em; }
        .output-item { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: #0a0a1a; border-radius: 6px; margin-bottom: 10px; }
        .output-info { display: flex; align-items: center; gap: 10px; }
        .output-type { background: #1a1a3a; padding: 4px 10px; border-radius: 4px; font-size: 0.85em; color: #d2a8ff; }
        .output-url { color: #8b949e; }
        .output-status { display: flex; align-items: center; gap: 5px; }
        .dot { width: 8px; height: 8px; border-radius: 50%; }
        .dot-ok { background: #3fb950; }
        .dot-err { background: #f85149; }
        .add-form { display: flex; gap: 10px; margin-top: 15px; flex-wrap: wrap; }
        .add-form input, .add-form select { background: #0a0a1a; border: 1px solid #2a2a4a; color: #e1e4e8; padding: 8px 12px; border-radius: 6px; }
        .add-form input { flex: 1; min-width: 200px; }
        .add-form button { background: #79c0ff; color: #000; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; }
        .remove-btn { background: none; border: none; color: #f85149; cursor: pointer; font-size: 1.2em; }
    </style>
</head>
<body>
    <div class="header"><h1>LogCourier</h1><p>Universal Log Forwarder</p></div>
    <div class="container">
        <div class="stats" id="stats"></div>
        <div class="section">
            <h2>Destinations</h2>
            <div id="outputs"></div>
            <div class="add-form">
                <select id="output-type">
                    <option value="elasticsearch">Elasticsearch</option>
                    <option value="cloudwatch">AWS CloudWatch</option>
                    <option value="datadog">Datadog Logs</option>
                    <option value="splunk">Splunk HEC</option>
                    <option value="loki">Grafana Loki</option>
                    <option value="http">Generic HTTP</option>
                </select>
                <input type="text" id="output-url" placeholder="https://your-destination.com/api">
                <input type="text" id="output-index" placeholder="Index/stream name (optional)">
                <button onclick="addOutput()">Add Destination</button>
            </div>
        </div>
        <div class="section">
            <h2>Fluent Forward Protocol</h2>
            <p style="color:#8b949e;">Send logs to <code style="background:#0a0a1a;padding:2px 8px;border-radius:4px;">logcourier:24224</code> using Fluentd forward protocol</p>
            <pre style="background:#0a0a1a;padding:15px;border-radius:6px;margin-top:10px;font-size:0.9em;">
# Docker Compose example
services:
  app:
    logging:
      driver: fluentd
      options:
        fluentd-address: logcourier:24224
        tag: "{{ '{{' }}.Name{{ '}}' }}"
            </pre>
        </div>
    </div>
    <script>
        async function refresh() {
            const res = await fetch('/api/status');
            const d = await res.json();
            document.getElementById('stats').innerHTML = `
                <div class="stat"><div class="value">${d.stats.received.toLocaleString()}</div><div class="label">Received</div></div>
                <div class="stat"><div class="value">${d.stats.forwarded.toLocaleString()}</div><div class="label">Forwarded</div></div>
                <div class="stat"><div class="value">${d.stats.dropped.toLocaleString()}</div><div class="label">Dropped</div></div>
                <div class="stat"><div class="value">${d.stats.errors.toLocaleString()}</div><div class="label">Errors</div></div>
                <div class="stat"><div class="value">${d.buffer_size}</div><div class="label">Buffer Size</div></div>
            `;
            document.getElementById('outputs').innerHTML = d.outputs.map((o, i) =>
                '<div class="output-item"><div class="output-info"><span class="output-type">'+o.type+'</span><span class="output-url">'+o.url+'</span></div><div class="output-status"><span class="dot '+(o.status==='ok'?'dot-ok':'dot-err')+'"></span><button class="remove-btn" onclick="removeOutput('+i+')">&times;</button></div></div>'
            ).join('') || '<p style="color:#8b949e;">No destinations configured</p>';
        }
        async function addOutput() {
            const type = document.getElementById('output-type').value;
            const url = document.getElementById('output-url').value;
            const index = document.getElementById('output-index').value;
            if(!url) return;
            await fetch('/api/outputs', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type,url,index})});
            document.getElementById('output-url').value = '';
            document.getElementById('output-index').value = '';
            refresh();
        }
        async function removeOutput(i) {
            await fetch('/api/outputs/'+i, {method:'DELETE'});
            refresh();
        }
        refresh();
        setInterval(refresh, 5000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(UI_HTML)

@app.route('/api/status')
def status():
    return jsonify({
        'stats': STATS,
        'outputs': OUTPUTS,
        'buffer_size': 0
    })

@app.route('/api/outputs', methods=['POST'])
def add_output():
    data = request.json
    OUTPUTS.append({
        'type': data.get('type', 'http'),
        'url': data.get('url', ''),
        'index': data.get('index', ''),
        'status': 'ok',
        'sent': 0
    })
    return jsonify({'status': 'ok'})

@app.route('/api/outputs/<int:index>', methods=['DELETE'])
def remove_output(index):
    if index < len(OUTPUTS):
        OUTPUTS.pop(index)
    return jsonify({'status': 'ok'})

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})

if __name__ == '__main__':
    port = int(os.getenv('UI_PORT', 8080))
    app.run(host='0.0.0.0', port=port)
