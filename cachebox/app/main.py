import os
import json
import redis
import threading
import time
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

REDIS_CLIENT = redis.Redis(host='localhost', port=6379, decode_responses=True)

UI_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>CacheBox - Redis Manager</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, monospace; background: #0d1117; color: #c9d1d9; }
        .header { background: #161b22; padding: 15px 30px; border-bottom: 1px solid #30363d; display: flex; justify-content: space-between; }
        .header h1 { color: #f85149; }
        .container { display: flex; }
        .sidebar { width: 200px; background: #161b22; border-right: 1px solid #30363d; min-height: calc(100vh - 56px); padding: 20px 0; }
        .sidebar a { display: block; padding: 10px 20px; color: #8b949e; text-decoration: none; }
        .sidebar a:hover, .sidebar a.active { color: #f85149; background: #1c2333; }
        .main { flex: 1; padding: 30px; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .stat { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; text-align: center; }
        .stat .value { font-size: 2em; font-weight: bold; color: #f85149; }
        .stat .label { color: #8b949e; font-size: 0.85em; margin-top: 5px; }
        .section { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .section h2 { color: #f85149; margin-bottom: 15px; font-size: 1.1em; }
        .cli { background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 15px; }
        .cli-output { height: 200px; overflow-y: auto; font-size: 0.9em; color: #8b949e; margin-bottom: 10px; }
        .cli-input { display: flex; gap: 10px; }
        .cli-input input { flex: 1; background: #161b22; border: 1px solid #30363d; color: #c9d1d9; padding: 10px; border-radius: 6px; font-family: monospace; }
        .cli-input button { background: #f85149; color: #fff; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #21262d; font-size: 0.9em; }
        th { color: #8b949e; font-weight: normal; }
        .key-type { padding: 2px 8px; border-radius: 4px; font-size: 0.8em; }
        .type-string { background: #1f6feb33; color: #58a6ff; }
        .type-hash { background: #a371f733; color: #bc8cff; }
        .type-list { background: #3fb95033; color: #3fb950; }
        .type-set { background: #d2992233; color: #d29922; }
        .type-zset { background: #f8514933; color: #f85149; }
    </style>
</head>
<body>
    <div class="header"><h1>CacheBox</h1><span style="color:#8b949e;">Redis Management UI</span></div>
    <div class="container">
        <div class="sidebar">
            <a href="#" class="active">Dashboard</a>
            <a href="#">Keys</a>
            <a href="#">CLI</a>
            <a href="#">Slow Log</a>
            <a href="#">Clients</a>
            <a href="#">Config</a>
        </div>
        <div class="main">
            <div class="stats" id="stats"></div>
            <div class="section">
                <h2>Keys</h2>
                <table><thead><tr><th>Key</th><th>Type</th><th>TTL</th><th>Size</th><th>Action</th></tr></thead>
                <tbody id="keys"></tbody></table>
            </div>
            <div class="section">
                <h2>Redis CLI</h2>
                <div class="cli">
                    <div class="cli-output" id="cli-output"><div style="color:#3fb950;">CacheBox CLI ready. Type commands like GET, SET, KEYS, INFO...</div></div>
                    <div class="cli-input"><input type="text" id="cli-input" placeholder="Enter Redis command..." onkeydown="if(event.key==='Enter')runCommand()"><button onclick="runCommand()">Run</button></div>
                </div>
            </div>
        </div>
    </div>
    <script>
        async function refresh() {
            const res = await fetch('/api/info');
            const d = await res.json();
            document.getElementById('stats').innerHTML = `
                <div class="stat"><div class="value">${d.keys}</div><div class="label">Total Keys</div></div>
                <div class="stat"><div class="value">${d.memory}</div><div class="label">Memory Used</div></div>
                <div class="stat"><div class="value">${d.connections}</div><div class="label">Connections</div></div>
                <div class="stat"><div class="value">${d.ops_per_sec}</div><div class="label">Ops/sec</div></div>
                <div class="stat"><div class="value">${d.hit_rate}%</div><div class="label">Hit Rate</div></div>
            `;
            document.getElementById('keys').innerHTML = (d.sample_keys||[]).map(k =>
                '<tr><td>'+k.key+'</td><td><span class="key-type type-'+k.type+'">'+k.type+'</span></td><td>'+k.ttl+'</td><td>'+k.size+'</td><td><button onclick="delKey(\\''+k.key+'\\')" style="background:#f85149;color:#fff;border:none;padding:4px 8px;border-radius:4px;cursor:pointer;">DEL</button></td></tr>'
            ).join('') || '<tr><td colspan="5" style="text-align:center;color:#8b949e;">No keys found</td></tr>';
        }
        async function runCommand() {
            const input = document.getElementById('cli-input');
            const cmd = input.value.trim();
            if(!cmd) return;
            const res = await fetch('/api/cli', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:cmd})});
            const d = await res.json();
            const output = document.getElementById('cli-output');
            output.innerHTML += '<div><span style="color:#58a6ff;">> '+cmd+'</span></div><div style="color:#c9d1d9;">'+JSON.stringify(d.result)+'</div>';
            output.scrollTop = output.scrollHeight;
            input.value = '';
            refresh();
        }
        async function delKey(key) {
            await fetch('/api/keys/'+key, {method:'DELETE'});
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

@app.route('/api/info')
def info():
    try:
        info = REDIS_CLIENT.info()
        keys = info.get('db0', {}).get('keys', 0)
        memory = info.get('used_memory_human', '0B')
        connections = info.get('connected_clients', 0)
        ops = info.get('instantaneous_ops_per_sec', 0)
        hits = info.get('keyspace_hits', 0)
        misses = info.get('keyspace_misses', 0)
        hit_rate = round(hits / (hits + misses) * 100, 1) if (hits + misses) > 0 else 0

        sample_keys = []
        for key in REDIS_CLIENT.keys('*')[:20]:
            ktype = REDIS_CLIENT.type(key)
            ttl = REDIS_CLIENT.ttl(key)
            size = REDIS_CLIENT.strlen(key) if ktype == 'string' else REDIS_CLIENT.llen(key) if ktype == 'list' else REDIS_CLIENT.hlen(key)
            sample_keys.append({'key': key, 'type': ktype, 'ttl': f'{ttl}s' if ttl > 0 else 'persistent', 'size': f'{size}B'})

        return jsonify({'keys': keys, 'memory': memory, 'connections': connections, 'ops_per_sec': ops, 'hit_rate': hit_rate, 'sample_keys': sample_keys})
    except Exception as e:
        return jsonify({'error': str(e), 'keys': 0, 'memory': '0B', 'connections': 0, 'ops_per_sec': 0, 'hit_rate': 0, 'sample_keys': []})

@app.route('/api/cli', methods=['POST'])
def cli():
    data = request.json
    try:
        parts = data['command'].split()
        result = REDIS_CLIENT.execute_command(*parts)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'result': str(e)})

@app.route('/api/keys/<key>', methods=['DELETE'])
def delete_key(key):
    REDIS_CLIENT.delete(key)
    return jsonify({'status': 'ok'})

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})

if __name__ == '__main__':
    port = int(os.getenv('UI_PORT', 8080))
    app.run(host='0.0.0.0', port=port)
