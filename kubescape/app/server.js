const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 8080;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const HTML = `
<!DOCTYPE html>
<html>
<head>
    <title>KubeScape - Kubernetes Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0d1117; color: #c9d1d9; }
        .sidebar { position: fixed; left: 0; top: 0; bottom: 0; width: 220px; background: #161b22; border-right: 1px solid #30363d; padding: 20px 0; }
        .sidebar h2 { color: #58a6ff; padding: 0 20px 20px; border-bottom: 1px solid #30363d; margin-bottom: 10px; }
        .sidebar a { display: block; padding: 10px 20px; color: #8b949e; text-decoration: none; }
        .sidebar a:hover, .sidebar a.active { color: #58a6ff; background: #1c2333; }
        .main { margin-left: 220px; padding: 30px; }
        .header { margin-bottom: 30px; }
        .header h1 { color: #58a6ff; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; }
        .card h3 { color: #58a6ff; margin-bottom: 10px; }
        .card .number { font-size: 2.5em; font-weight: bold; }
        .card .label { color: #8b949e; }
        table { width: 100%; border-collapse: collapse; background: #161b22; border-radius: 8px; overflow: hidden; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #30363d; }
        th { background: #1c2333; color: #58a6ff; }
        .status-running { color: #3fb950; }
        .status-pending { color: #d29922; }
        .status-failed { color: #f85149; }
        .badge { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 0.85em; background: #1c2333; }
    </style>
</head>
<body>
    <div class="sidebar">
        <h2>KubeScape</h2>
        <a href="#" class="active">Overview</a>
        <a href="#">Pods</a>
        <a href="#">Deployments</a>
        <a href="#">Services</a>
        <a href="#">Events</a>
        <a href="#">Logs</a>
    </div>
    <div class="main">
        <div class="header"><h1>Kubernetes Cluster Overview</h1><p>Real-time cluster state</p></div>
        <div class="grid">
            <div class="card"><h3>Nodes</h3><div class="number" id="nodes">-</div><div class="label">cluster nodes</div></div>
            <div class="card"><h3>Pods</h3><div class="number" id="pods">-</div><div class="label">total pods</div></div>
            <div class="card"><h3>Deployments</h3><div class="number" id="deployments">-</div><div class="label">active deployments</div></div>
            <div class="card"><h3>Services</h3><div class="number" id="services">-</div><div class="label">cluster services</div></div>
        </div>
        <h2 style="margin-bottom:15px;">Pods</h2>
        <table><thead><tr><th>Name</th><th>Namespace</th><th>Status</th><th>Restarts</th><th>Age</th></tr></thead>
        <tbody id="pod-list"><tr><td colspan="5" style="text-align:center;color:#8b949e;">Connect to a cluster to see pods</td></tr></tbody></table>
    </div>
    <script>
        setInterval(async () => {
            try {
                const res = await fetch('/api/cluster');
                const data = await res.json();
                if(data.error) return;
                document.getElementById('nodes').textContent = data.nodes;
                document.getElementById('pods').textContent = data.pods.total;
                document.getElementById('deployments').textContent = data.deployments;
                document.getElementById('services').textContent = data.services;
                document.getElementById('pod-list').innerHTML = data.pod_list.map(p => 
                    '<tr><td>'+p.name+'</td><td>'+p.namespace+'</td><td class="status-'+p.status+'">'+p.status+'</td><td>'+p.restarts+'</td><td>'+p.age+'</td></tr>'
                ).join('');
            } catch(e) {}
        }, 10000);
    </script>
</body>
</html>`;

app.get('/', (req, res) => res.send(HTML));

app.get('/api/cluster', (req, res) => {
    // In production, this connects to Kubernetes API
    // For demo, returns mock data
    res.json({
        nodes: 3,
        pods: { total: 12, running: 10, pending: 1, failed: 1 },
        deployments: 5,
        services: 8,
        pod_list: [
            { name: 'web-frontend-abc123', namespace: 'default', status: 'running', restarts: 0, age: '3d' },
            { name: 'api-server-def456', namespace: 'default', status: 'running', restarts: 2, age: '5d' },
            { name: 'redis-cache-ghi789', namespace: 'cache', status: 'running', restarts: 0, age: '10d' },
            { name: 'worker-job-jkl012', namespace: 'jobs', status: 'pending', restarts: 0, age: '1m' },
            { name: 'db-migrator-mno345', namespace: 'default', status: 'failed', restarts: 3, age: '2h' },
        ]
    });
});

app.get('/api/health', (req, res) => res.json({ status: 'ok', version: '1.0.0' }));

app.listen(PORT, '0.0.0.0', () => {
    console.log(`KubeScape dashboard running on port ${PORT}`);
});
