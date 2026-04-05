const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 8080;

app.use(express.json());
app.use(express.static(path.join(__dirname, '../public')));

const HTML = `
<!DOCTYPE html>
<html>
<head>
    <title>KubeCaptain - Kubernetes Management</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #0d1117; color: #c9d1d9; }
        .sidebar { position: fixed; left: 0; top: 0; bottom: 0; width: 240px; background: #161b22; border-right: 1px solid #30363d; padding: 20px 0; z-index: 100; }
        .sidebar h2 { color: #f78166; padding: 0 20px 20px; border-bottom: 1px solid #30363d; margin-bottom: 10px; font-size: 1.2em; }
        .sidebar a { display: block; padding: 10px 20px; color: #8b949e; text-decoration: none; font-size: 0.95em; }
        .sidebar a:hover, .sidebar a.active { color: #f78166; background: #1c2333; }
        .main { margin-left: 240px; padding: 30px; }
        .header { margin-bottom: 30px; display: flex; justify-content: space-between; align-items: center; }
        .header h1 { color: #f78166; }
        .cluster-selector { background: #161b22; border: 1px solid #30363d; color: #c9d1d9; padding: 8px 12px; border-radius: 6px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; }
        .card h3 { color: #f78166; margin-bottom: 8px; font-size: 0.9em; }
        .card .value { font-size: 2em; font-weight: bold; }
        .card .sub { color: #8b949e; font-size: 0.85em; }
        .section { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .section h2 { color: #f78166; margin-bottom: 15px; font-size: 1.1em; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #21262d; font-size: 0.9em; }
        th { color: #8b949e; font-weight: normal; }
        .status-ok { color: #3fb950; }
        .status-warn { color: #d29922; }
        .status-err { color: #f85149; }
        .btn { background: #f78166; color: #000; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; font-size: 0.9em; }
        .btn-secondary { background: #21262d; color: #c9d1d9; border: 1px solid #30363d; }
        .actions { display: flex; gap: 10px; margin-top: 15px; }
    </style>
</head>
<body>
    <div class="sidebar">
        <h2>KubeCaptain</h2>
        <a href="#" class="active">Dashboard</a>
        <a href="#">Workloads</a>
        <a href="#">Services</a>
        <a href="#">ConfigMaps</a>
        <a href="#">GitOps</a>
        <a href="#">Helm Charts</a>
        <a href="#">Terminal</a>
        <a href="#">Settings</a>
    </div>
    <div class="main">
        <div class="header">
            <h1>Cluster Dashboard</h1>
            <select class="cluster-selector"><option>minikube (default)</option><option>production-us-east</option></select>
        </div>
        <div class="grid">
            <div class="card"><h3>Nodes</h3><div class="value">3</div><div class="sub">all healthy</div></div>
            <div class="card"><h3>Pods</h3><div class="value">24</div><div class="sub">22 running, 2 pending</div></div>
            <div class="card"><h3>Deployments</h3><div class="value">8</div><div class="sub">all up to date</div></div>
            <div class="card"><h3>Services</h3><div class="value">12</div><div class="sub">6 ClusterIP, 4 LoadBalancer, 2 NodePort</div></div>
        </div>
        <div class="section">
            <h2>Recent Events</h2>
            <table><thead><tr><th>Time</th><th>Type</th><th>Resource</th><th>Message</th></tr></thead>
            <tbody>
                <tr><td>2m ago</td><td class="status-ok">Normal</td><td>Deployment/web</td><td>Scaled up replica set web-abc123 to 3</td></tr>
                <tr><td>5m ago</td><td class="status-ok">Normal</td><td>Pod/api-def456</td><td>Started container api-server</td></tr>
                <tr><td>12m ago</td><td class="status-warn">Warning</td><td>Pod/db-ghi789</td><td>Liveness probe failed: connection refused</td></tr>
                <tr><td>1h ago</td><td class="status-ok">Normal</td><td>Node/worker-1</td><td>Node ready</td></tr>
            </tbody></table>
        </div>
        <div class="section">
            <h2>GitOps Status</h2>
            <p style="color:#8b949e;margin-bottom:10px;">Sync with Git repository for declarative management</p>
            <div class="actions">
                <button class="btn" onclick="alert('GitOps sync initiated')">Sync Now</button>
                <button class="btn btn-secondary" onclick="alert('Configure GitOps in Settings')">Configure</button>
            </div>
        </div>
    </div>
</body>
</html>`;

app.get('/', (req, res) => res.send(HTML));

app.get('/api/cluster', (req, res) => {
    res.json({
        name: 'minikube',
        version: '1.29.0',
        nodes: 3,
        pods: { total: 24, running: 22, pending: 2, failed: 0 },
        deployments: 8,
        services: 12,
        namespaces: ['default', 'kube-system', 'monitoring', 'ingress']
    });
});

app.get('/api/health', (req, res) => res.json({ status: 'ok', version: '1.0.0' }));

app.post('/api/gitops/sync', (req, res) => {
    res.json({ status: 'syncing', message: 'GitOps sync initiated' });
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`KubeCaptain running on port ${PORT}`);
});
