import os
import json
import time
import threading
import logging
from datetime import datetime
from flask import Flask, jsonify, render_template_string
from prometheus_client import start_http_server, Gauge, Counter, generate_latest, CONTENT_TYPE_LATEST
import psutil

logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO').upper())
logger = logging.getLogger('watchtower')

app = Flask(__name__)

# Metrics
container_cpu_usage = Gauge('container_cpu_percent', 'Container CPU usage', ['container_name', 'container_id'])
container_memory_usage = Gauge('container_memory_mb', 'Container memory usage in MB', ['container_name', 'container_id'])
container_network_rx = Gauge('container_network_rx_bytes', 'Container network received bytes', ['container_name', 'container_id'])
container_network_tx = Gauge('container_network_tx_bytes', 'Container network transmitted bytes', ['container_name', 'container_id'])
container_status = Gauge('container_status', 'Container status (1=running, 0=stopped)', ['container_name', 'container_id'])
container_restart_count = Counter('container_restarts_total', 'Container restart count', ['container_name', 'container_id'])
total_containers = Gauge('total_containers', 'Total number of containers')
running_containers = Gauge('running_containers', 'Number of running containers')

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>WatchTower - Container Monitor</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #1a1a2e; color: #eee; }
        .header { text-align: center; margin-bottom: 30px; }
        .header h1 { color: #00d4ff; margin: 0; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .stat-card { background: #16213e; padding: 20px; border-radius: 10px; text-align: center; border: 1px solid #0f3460; }
        .stat-card h3 { margin: 0 0 10px 0; color: #00d4ff; }
        .stat-card .value { font-size: 2em; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; background: #16213e; border-radius: 10px; overflow: hidden; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #0f3460; }
        th { background: #0f3460; color: #00d4ff; }
        .status-running { color: #00ff88; }
        .status-stopped { color: #ff4757; }
        .refresh { text-align: center; margin: 20px 0; color: #666; }
    </style>
</head>
<body>
    <div class="header">
        <h1>WatchTower Container Monitor</h1>
        <p>Real-time container metrics and status</p>
    </div>
    <div class="stats" id="stats"></div>
    <table id="containers">
        <thead>
            <tr><th>Container</th><th>ID</th><th>Status</th><th>CPU %</th><th>Memory (MB)</th><th>Net RX</th><th>Net TX</th></tr>
        </thead>
        <tbody id="container-list"></tbody>
    </table>
    <div class="refresh">Auto-refreshes every 15 seconds | Metrics: <a href="/metrics" style="color: #00d4ff;">/metrics</a></div>
    <script>
        async function fetchData() {
            const res = await fetch('/api/data');
            const data = await res.json();
            document.getElementById('stats').innerHTML = `
                <div class="stat-card"><h3>Total Containers</h3><div class="value">${data.total}</div></div>
                <div class="stat-card"><h3>Running</h3><div class="value" style="color:#00ff88">${data.running}</div></div>
                <div class="stat-card"><h3>Stopped</h3><div class="value" style="color:#ff4757">${data.stopped}</div></div>
                <div class="stat-card"><h3>Total CPU %</h3><div class="value">${data.total_cpu.toFixed(1)}</div></div>
                <div class="stat-card"><h3>Total Memory (MB)</h3><div class="value">${data.total_memory.toFixed(0)}</div></div>
            `;
            document.getElementById('container-list').innerHTML = data.containers.map(c => `
                <tr>
                    <td>${c.name}</td>
                    <td>${c.id.substring(0,12)}</td>
                    <td class="${c.status === 'running' ? 'status-running' : 'status-stopped'}">${c.status}</td>
                    <td>${c.cpu.toFixed(1)}</td>
                    <td>${c.memory.toFixed(0)}</td>
                    <td>${(c.net_rx / 1024).toFixed(1)} KB</td>
                    <td>${(c.net_tx / 1024).toFixed(1)} KB</td>
                </tr>
            `).join('');
        }
        fetchData();
        setInterval(fetchData, 15000);
    </script>
</body>
</html>
'''

class ContainerMonitor:
    def __init__(self):
        self.containers = {}
        self.data_lock = threading.Lock()

    def get_system_containers(self):
        """Get container info using psutil as fallback (simulated for standalone mode)"""
        try:
            import docker
            client = docker.DockerClient(base_url='unix:///var/run/docker.sock')
            containers = client.containers.list(all=True)
            result = []
            for c in containers:
                stats = c.stats(stream=False)
                result.append({
                    'name': c.name,
                    'id': c.id,
                    'status': c.status,
                    'cpu': stats.get('cpu_stats', {}).get('cpu_usage', {}).get('total_usage', 0) / 1e6,
                    'memory': stats.get('memory_stats', {}).get('usage', 0) / 1024 / 1024,
                    'network': stats.get('networks', {}),
                })
            return result
        except Exception as e:
            logger.warning(f"Docker not available, using system metrics: {e}")
            return self.get_process_metrics()

    def get_process_metrics(self):
        """Fallback to system process metrics when Docker socket not available"""
        result = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'status']):
            try:
                info = proc.info
                result.append({
                    'name': info['name'] or 'unknown',
                    'id': str(info['pid']),
                    'status': info['status'],
                    'cpu': info['cpu_percent'] or 0,
                    'memory': (info['memory_info'].rss / 1024 / 1024) if info['memory_info'] else 0,
                    'network': {},
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return result[:50]

    def update_metrics(self):
        """Collect and update metrics"""
        while True:
            try:
                containers = self.get_system_containers()
                running = 0
                stopped = 0
                total_cpu = 0
                total_memory = 0

                with self.data_lock:
                    self.containers = containers

                for c in containers:
                    container_cpu_usage.labels(c['name'], c['id'][:12]).set(c['cpu'])
                    container_memory_usage.labels(c['name'], c['id'][:12]).set(c['memory'])
                    container_status.labels(c['name'], c['id'][:12]).set(1 if c['status'] == 'running' else 0)

                    if c['status'] == 'running':
                        running += 1
                        total_cpu += c['cpu']
                        total_memory += c['memory']
                    else:
                        stopped += 1

                total_containers.set(len(containers))
                running_containers.set(running)

            except Exception as e:
                logger.error(f"Error collecting metrics: {e}")

            time.sleep(15)

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/api/data')
def api_data():
    monitor = app.config['monitor']
    with monitor.data_lock:
        containers = monitor.containers
    return jsonify({
        'total': len(containers),
        'running': sum(1 for c in containers if c['status'] == 'running'),
        'stopped': sum(1 for c in containers if c['status'] != 'running'),
        'total_cpu': sum(c['cpu'] for c in containers),
        'total_memory': sum(c['memory'] for c in containers),
        'containers': containers
    })

if __name__ == '__main__':
    metric_port = int(os.getenv('METRIC_PORT', 9090))
    dashboard_port = int(os.getenv('DASHBOARD_PORT', 3000))

    monitor = ContainerMonitor()
    app.config['monitor'] = monitor

    start_http_server(metric_port)
    logger.info(f"Prometheus metrics available on port {metric_port}")

    collector_thread = threading.Thread(target=monitor.update_metrics, daemon=True)
    collector_thread.start()

    logger.info(f"Dashboard available on port {dashboard_port}")
    app.run(host='0.0.0.0', port=dashboard_port)
