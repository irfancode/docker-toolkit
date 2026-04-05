import os
import json
import threading
import logging
from flask import Flask, jsonify, render_template_string, request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('signalpipe')

app = Flask(__name__)

PIPELINES = {
    'metrics': {'received': 0, 'forwarded': 0, 'dropped': 0, 'destinations': []},
    'logs': {'received': 0, 'forwarded': 0, 'dropped': 0, 'destinations': []},
    'traces': {'received': 0, 'forwarded': 0, 'dropped': 0, 'destinations': []},
}

UI_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>SignalPipe - Telemetry Router</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0a0a1a; color: #e1e4e8; }
        .header { background: #111128; padding: 20px 30px; border-bottom: 1px solid #2a2a4a; }
        .header h1 { color: #00d4aa; }
        .container { padding: 30px; }
        .pipeline-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .pipeline-card { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; }
        .pipeline-card h3 { color: #00d4aa; margin-bottom: 15px; display: flex; align-items: center; gap: 10px; }
        .pipeline-card .status { width: 10px; height: 10px; background: #3fb950; border-radius: 50%; }
        .stat-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #2a2a4a; }
        .stat-row:last-child { border: none; }
        .stat-label { color: #8b949e; }
        .stat-value { font-weight: bold; }
        .destinations { margin-top: 15px; }
        .dest-tag { display: inline-block; background: #1a1a3a; padding: 4px 10px; border-radius: 4px; margin: 3px; font-size: 0.85em; color: #58a6ff; }
        .config-section { background: #111128; border: 1px solid #2a2a4a; border-radius: 8px; padding: 20px; margin-top: 20px; }
        .config-section h3 { color: #00d4aa; margin-bottom: 15px; }
        pre { background: #0a0a1a; padding: 15px; border-radius: 6px; overflow-x: auto; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="header"><h1>SignalPipe</h1><p>Universal Telemetry Router</p></div>
    <div class="container">
        <div class="pipeline-grid" id="pipelines"></div>
        <div class="config-section">
            <h3>Quick Setup</h3>
            <p style="color:#8b949e;margin-bottom:10px;">Send telemetry to SignalPipe, route it anywhere:</p>
            <pre>
# OTLP gRPC endpoint
export OTEL_EXPORTER_OTLP_ENDPOINT=http://signalpipe:4317

# OTLP HTTP endpoint  
export OTEL_EXPORTER_OTLP_ENDPOINT=http://signalpipe:4318

# Configure destinations via API
curl -X POST http://localhost:9090/api/destinations \\
  -H "Content-Type: application/json" \\
  -d '{"type":"metrics","url":"http://prometheus:9090/api/v1/write"}'
            </pre>
        </div>
    </div>
    <script>
        async function refresh() {
            const res = await fetch('/api/status');
            const data = await res.json();
            document.getElementById('pipelines').innerHTML = Object.entries(data.pipelines).map(([name, p]) =>
                '<div class="pipeline-card"><h3><span class="status"></span>'+name.charAt(0).toUpperCase()+name.slice(1)+'</h3>'+
                '<div class="stat-row"><span class="stat-label">Received</span><span class="stat-value">'+p.received.toLocaleString()+'</span></div>'+
                '<div class="stat-row"><span class="stat-label">Forwarded</span><span class="stat-value">'+p.forwarded.toLocaleString()+'</span></div>'+
                '<div class="stat-row"><span class="stat-label">Dropped</span><span class="stat-value">'+p.dropped.toLocaleString()+'</span></div>'+
                '<div class="destinations">'+(p.destinations.length ? p.destinations.map(d=>'<span class="dest-tag">'+d+'</span>').join('') : '<span style="color:#8b949e">No destinations configured</span>')+'</div></div>'
            ).join('');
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
    return jsonify({'pipelines': PIPELINES, 'uptime': '2h 15m'})

@app.route('/api/destinations', methods=['POST'])
def add_destination():
    data = request.json
    ptype = data.get('type', 'metrics')
    url = data.get('url', '')
    if ptype in PIPELINES:
        if url not in PIPELINES[ptype]['destinations']:
            PIPELINES[ptype]['destinations'].append(url)
    return jsonify({'status': 'ok'})

@app.route('/v1/logs', methods=['POST'])
@app.route('/v1/metrics', methods=['POST'])
@app.route('/v1/traces', methods=['POST'])
def receive_telemetry():
    ptype = request.path.split('/')[-1]
    PIPELINES[ptype]['received'] += 1
    PIPELINES[ptype]['forwarded'] += 1
    return jsonify({'status': 'ok'})

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})

if __name__ == '__main__':
    port = int(os.getenv('UI_PORT', 9090))
    app.run(host='0.0.0.0', port=port)
