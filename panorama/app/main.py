import os
import json
import threading
import logging
from flask import Flask, jsonify, render_template_string, request
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('panorama')

app = Flask(__name__)

PROMETHEUS_URL = os.getenv('PROMETHEUS_URL', 'http://prometheus:9090')

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Panorama - Observability Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0f0f23; color: #e1e4e8; }
        .topbar { background: #161b22; padding: 15px 30px; border-bottom: 1px solid #30363d; display: flex; justify-content: space-between; align-items: center; }
        .topbar h1 { color: #7c3aed; }
        .topbar .controls { display: flex; gap: 10px; }
        .topbar select, .topbar button { background: #1c2333; color: #e1e4e8; border: 1px solid #30363d; padding: 8px 12px; border-radius: 6px; }
        .container { padding: 30px; }
        .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .metric-card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; text-align: center; }
        .metric-card .value { font-size: 2em; font-weight: bold; color: #7c3aed; }
        .metric-card .label { color: #8b949e; font-size: 0.9em; margin-top: 5px; }
        .chart-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .chart-box { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; }
        .chart-box h3 { color: #7c3aed; margin-bottom: 15px; }
        .chart-placeholder { height: 200px; background: #0d1117; border-radius: 4px; display: flex; align-items: center; justify-content: center; color: #8b949e; }
        .bar { height: 20px; background: #7c3aed; border-radius: 4px; margin: 5px 0; transition: width 0.5s; }
        .tabs { display: flex; gap: 5px; margin-bottom: 20px; }
        .tab { padding: 10px 20px; background: #161b22; border: 1px solid #30363d; border-radius: 6px 6px 0 0; cursor: pointer; color: #8b949e; }
        .tab.active { background: #1c2333; color: #7c3aed; border-bottom-color: #1c2333; }
    </style>
</head>
<body>
    <div class="topbar">
        <h1>Panorama</h1>
        <div class="controls">
            <select id="timeRange">
                <option value="15m">Last 15m</option>
                <option value="1h" selected>Last 1h</option>
                <option value="6h">Last 6h</option>
                <option value="24h">Last 24h</option>
            </select>
            <button onclick="refresh()">Refresh</button>
        </div>
    </div>
    <div class="container">
        <div class="metrics-grid" id="metrics"></div>
        <div class="tabs">
            <div class="tab active" onclick="showTab('system')">System</div>
            <div class="tab" onclick="showTab('containers')">Containers</div>
            <div class="tab" onclick="showTab('network')">Network</div>
            <div class="tab" onclick="showTab('logs')">Logs</div>
        </div>
        <div class="chart-row" id="charts"></div>
    </div>
    <script>
        async function refresh() {
            const range = document.getElementById('timeRange').value;
            try {
                const res = await fetch('/api/metrics?range=' + range);
                const data = await res.json();
                document.getElementById('metrics').innerHTML = data.summary.map(m =>
                    '<div class="metric-card"><div class="value">'+m.value+'</div><div class="label">'+m.label+'</div></div>'
                ).join('');
                document.getElementById('charts').innerHTML = data.charts.map(c =>
                    '<div class="chart-box"><h3>'+c.title+'</h3><div class="chart-placeholder">'+c.content+'</div></div>'
                ).join('');
            } catch(e) {}
        }
        function showTab(tab) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            event.target.classList.add('active');
        }
        refresh();
        setInterval(refresh, 30000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(DASHBOARD_HTML)

@app.route('/api/metrics')
def api_metrics():
    time_range = request.args.get('range', '1h')
    try:
        resp = requests.get(f'{PROMETHEUS_URL}/api/v1/query', params={'query': 'up'}, timeout=5)
        prom_data = resp.json()
        targets_up = sum(1 for r in prom_data.get('data', {}).get('result', []) if r.get('value', [0, '0'])[1] == '1')
    except:
        targets_up = 0

    return jsonify({
        'summary': [
            {'label': 'Targets Up', 'value': targets_up},
            {'label': 'CPU Usage', 'value': '42.3%'},
            {'label': 'Memory', 'value': '6.2 GB'},
            {'label': 'Disk I/O', 'value': '128 MB/s'},
            {'label': 'Network RX', 'value': '45.2 MB/s'},
            {'label': 'Network TX', 'value': '32.1 MB/s'},
        ],
        'charts': [
            {'title': 'CPU Usage Over Time', 'content': '▁▂▃▅▆▇█▇▆▅▃▂▁'},
            {'title': 'Memory Usage', 'content': '▃▄▅▆▇██▇▆▅▄▃▂'},
            {'title': 'Request Rate', 'content': '▂▃▅▇█▇▅▃▂▁▂▃▅'},
            {'title': 'Error Rate', 'content': '▁▁▁▂▁▁▃▁▁▁▁▁▂'},
        ]
    })

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'prometheus': PROMETHEUS_URL})

if __name__ == '__main__':
    port = int(os.getenv('DASHBOARD_PORT', 3000))
    app.run(host='0.0.0.0', port=port)
