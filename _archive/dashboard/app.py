"""FastAPI dashboard application."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from config import settings
from db.database import close_db
from db.migrations import init_db
from dashboard.routes import router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(title="WebFarm Agent", version="1.0.0")

    @app.on_event("startup")
    async def startup():
        await init_db()
        logger.info("Database initialized")

    @app.on_event("shutdown")
    async def shutdown():
        await close_db()
        logger.info("Database closed")

    # API routes
    app.include_router(router)

    # Serve generated sites
    app.mount("/sites", StaticFiles(directory=settings.sites_dir, html=True), name="sites")

    # Serve dashboard static files
    app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")

    # Dashboard HTML
    @app.get("/", response_class=HTMLResponse)
    async def dashboard():
        return DASHBOARD_HTML

    return app


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WebFarm Agent — Dashboard</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; }

  .header { background: linear-gradient(135deg, #1e293b, #334155); padding: 20px 30px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #334155; }
  .header h1 { font-size: 22px; color: #f8fafc; }
  .header .status { display: flex; align-items: center; gap: 8px; }
  .header .dot { width: 10px; height: 10px; border-radius: 50%; }
  .dot.active { background: #22c55e; animation: pulse 2s infinite; }
  .dot.inactive { background: #64748b; }
  @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }

  .container { max-width: 1200px; margin: 0 auto; padding: 24px; }

  .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }
  .stat-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; }
  .stat-card .label { font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }
  .stat-card .value { font-size: 32px; font-weight: 700; color: #f8fafc; margin-top: 4px; }
  .stat-card .sub { font-size: 13px; color: #64748b; margin-top: 2px; }

  .controls { display: flex; gap: 12px; margin-bottom: 24px; flex-wrap: wrap; }
  .btn { padding: 10px 20px; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.2s; }
  .btn-primary { background: #6366f1; color: #fff; }
  .btn-primary:hover { background: #4f46e5; }
  .btn-danger { background: #ef4444; color: #fff; }
  .btn-danger:hover { background: #dc2626; }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; }

  input[type="text"], input[type="number"] { background: #1e293b; border: 1px solid #334155; color: #e2e8f0; padding: 10px 14px; border-radius: 8px; font-size: 14px; }
  input::placeholder { color: #64748b; }

  .pipeline-stage { display: flex; align-items: center; gap: 8px; padding: 4px 0; font-size: 14px; }
  .pipeline-stage .check { color: #22c55e; }
  .pipeline-stage .pending { color: #64748b; }
  .pipeline-stage .running { color: #f59e0b; }

  .table-wrap { background: #1e293b; border: 1px solid #334155; border-radius: 12px; overflow: hidden; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; padding: 12px 16px; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; background: #0f172a; border-bottom: 1px solid #334155; }
  td { padding: 12px 16px; font-size: 14px; border-bottom: 1px solid #1e293b; }
  tr:hover td { background: #334155; }

  .badge { display: inline-block; padding: 3px 10px; border-radius: 9999px; font-size: 12px; font-weight: 600; }
  .badge-new { background: #1e40af20; color: #60a5fa; }
  .badge-analyzed { background: #7c3aed20; color: #a78bfa; }
  .badge-site_generated { background: #0d948820; color: #2dd4bf; }
  .badge-contacted { background: #ca8a0420; color: #fbbf24; }
  .badge-paid { background: #16a34a20; color: #4ade80; }
  .badge-delivered { background: #22c55e20; color: #86efac; }

  .section { margin-bottom: 24px; }
  .section h2 { font-size: 18px; margin-bottom: 12px; color: #f8fafc; }

  .pipeline-info { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-bottom: 24px; }

  /* Modal */
  .modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; z-index: 1000; }
  .modal { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 24px; min-width: 500px; max-width: 700px; max-height: 80vh; overflow-y: auto; }
  .modal h3 { font-size: 18px; margin-bottom: 16px; color: #f8fafc; }
  .modal .close-btn { float: right; background: none; border: none; color: #94a3b8; font-size: 20px; cursor: pointer; }
  .modal .close-btn:hover { color: #f8fafc; }
  .page-list { list-style: none; padding: 0; }
  .page-list li { display: flex; align-items: center; justify-content: space-between; padding: 10px 12px; border-bottom: 1px solid #334155; }
  .page-list li:last-child { border-bottom: none; }
  .page-status { font-size: 12px; }
  .page-status.completed { color: #22c55e; }
  .page-status.generating { color: #f59e0b; }
  .page-status.pending { color: #64748b; }
  .page-status.failed { color: #ef4444; }
  .badge-multi { background: #6366f120; color: #818cf8; }
  .badge-single { background: #64748b20; color: #94a3b8; }
</style>
</head>
<body>
<div class="header">
  <h1>WebFarm Agent</h1>
  <div class="status">
    <div class="dot" id="statusDot"></div>
    <span id="statusText">Loading...</span>
  </div>
</div>

<div class="container">
  <div class="stats-grid" id="statsGrid"></div>

  <div class="pipeline-info">
    <h2 style="margin-bottom: 12px;">Pipeline Control</h2>
    <div class="controls">
      <input type="text" id="queryInput" placeholder="Search query (e.g. кафе Москва)" style="flex: 1; min-width: 200px;">
      <input type="number" id="limitInput" placeholder="Limit" value="5" style="width: 80px;">
      <button class="btn btn-primary" id="startBtn" onclick="startPipeline()">Start Pipeline</button>
      <button class="btn btn-danger" id="stopBtn" onclick="stopPipeline()" disabled>Stop</button>
    </div>
    <div id="pipelineStages"></div>
  </div>

  <div class="section">
    <h2>Businesses</h2>
    <div class="controls" style="margin-bottom: 12px;">
      <button class="btn btn-primary" onclick="loadBusinesses()">Refresh</button>
      <button class="btn btn-primary" onclick="loadBusinesses('new')" style="background: #1e40af;">New</button>
      <button class="btn btn-primary" onclick="loadBusinesses('analyzed')" style="background: #7c3aed;">Analyzed</button>
      <button class="btn btn-primary" onclick="loadBusinesses('site_generated')" style="background: #0d9488;">Generated</button>
      <button class="btn btn-primary" onclick="loadBusinesses('contacted')" style="background: #ca8a04;">Contacted</button>
      <button class="btn btn-primary" onclick="loadBusinesses('paid')" style="background: #16a34a;">Paid</button>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Category</th>
            <th>Address</th>
            <th>Score</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody id="businessesTable"></tbody>
      </table>
    </div>
  </div>
</div>

<script>
const API = '/api';
const STAGES = ['scrape', 'analyze', 'generate', 'outreach', 'payment'];

async function fetchJSON(url, opts) {
  const res = await fetch(url, opts);
  return res.json();
}

async function loadStats() {
  const data = await fetchJSON(`${API}/stats`);
  document.getElementById('statsGrid').innerHTML = `
    <div class="stat-card"><div class="label">Total Businesses</div><div class="value">${data.total_businesses}</div></div>
    <div class="stat-card"><div class="label">Sites Generated</div><div class="value">${data.sites_generated}</div></div>
    <div class="stat-card"><div class="label">Emails Sent</div><div class="value">${data.emails_sent}</div></div>
    <div class="stat-card"><div class="label">Payments</div><div class="value">${data.payments_received}</div><div class="sub">${data.revenue.toLocaleString()} ₽</div></div>
  `;
}

async function loadPipelineStatus() {
  const data = await fetchJSON(`${API}/pipeline/status`);
  const dot = document.getElementById('statusDot');
  const text = document.getElementById('statusText');
  const startBtn = document.getElementById('startBtn');
  const stopBtn = document.getElementById('stopBtn');

  dot.className = data.running ? 'dot active' : 'dot inactive';
  text.textContent = data.running ? `Running: ${data.current_stage || '...'}` : 'Idle';
  startBtn.disabled = data.running;
  stopBtn.disabled = !data.running;

  const stagesHtml = STAGES.map(s => {
    let icon, cls;
    if (data.completed_stages.includes(s)) { icon = '✓'; cls = 'check'; }
    else if (data.current_stage === s) { icon = '⟳'; cls = 'running'; }
    else { icon = '○'; cls = 'pending'; }
    return `<div class="pipeline-stage"><span class="${cls}">${icon}</span> ${s}</div>`;
  }).join('');
  document.getElementById('pipelineStages').innerHTML = stagesHtml;

  if (data.error) {
    document.getElementById('pipelineStages').innerHTML += `<div style="color: #ef4444; margin-top: 8px;">Error: ${data.error}</div>`;
  }
}

async function loadBusinesses(status) {
  const url = status ? `${API}/businesses?status=${status}` : `${API}/businesses`;
  const data = await fetchJSON(url);
  const tbody = document.getElementById('businessesTable');
  tbody.innerHTML = data.businesses.map(b => `
    <tr>
      <td>${b.id}</td>
      <td>${b.name}</td>
      <td>${b.category || '—'}</td>
      <td>${b.address || '—'}</td>
      <td>${b.website_score >= 0 ? b.website_score : '—'}</td>
      <td><span class="badge badge-${b.status}">${b.status}</span></td>
      <td>
        ${['site_generated','contacted','paid','delivered'].includes(b.status) ? `<a href="/sites/${b.id}/index.html" target="_blank" style="color: #60a5fa;">Preview</a>` : ''}
        ${b.status === 'delivered' ? ` <a href="#" onclick="showSitePages(${b.id}); return false;" style="color: #818cf8; margin-left: 8px;">Pages</a>` : ''}
        ${['site_generated','contacted','paid'].includes(b.status) ? `<a href="#" onclick="generateMultipage(${b.id}); return false;" style="color: #22c55e; margin-left: 8px;">Generate Final</a>` : ''}
      </td>
    </tr>
  `).join('');
}

async function startPipeline() {
  const query = document.getElementById('queryInput').value || 'кафе Москва';
  const limit = parseInt(document.getElementById('limitInput').value) || 5;
  await fetchJSON(`${API}/pipeline/start`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({queries: [query], limit})
  });
  refresh();
}

async function stopPipeline() {
  await fetchJSON(`${API}/pipeline/stop`, {method: 'POST'});
  refresh();
}

function refresh() {
  loadStats();
  loadPipelineStatus();
  loadBusinesses();
}

async function generateMultipage(businessId) {
  if (!confirm('Сгенерировать финальный многостраничный сайт? Это займёт 1-2 минуты.')) return;
  const btn = event.target;
  btn.textContent = 'Generating...';
  btn.style.pointerEvents = 'none';
  btn.style.opacity = '0.5';
  try {
    const res = await fetch(`${API}/sites/generate-multipage/${businessId}`, {method: 'POST'});
    const data = await res.json();
    if (res.ok) {
      alert('Сайт успешно сгенерирован!');
      refresh();
    } else {
      alert('Ошибка: ' + (data.detail || 'Unknown error'));
    }
  } catch (e) {
    alert('Ошибка сети: ' + e.message);
  } finally {
    btn.textContent = 'Generate Final';
    btn.style.pointerEvents = '';
    btn.style.opacity = '';
  }
}

async function showSitePages(businessId) {
  // Find the site record for this business (version 2 / multi)
  const bizData = await fetchJSON(`${API}/businesses/${businessId}`);
  const multiSite = bizData.sites.find(s => s.version === 2) || bizData.sites[bizData.sites.length - 1];
  if (!multiSite) { alert('No site found'); return; }

  const data = await fetchJSON(`${API}/sites/${multiSite.id}/pages`);
  const site = data.site;
  const pages = data.pages;

  const pagesHtml = pages.length > 0
    ? pages.map(p => `<li>
        <div>
          <strong>${p.title}</strong> <span style="color: #64748b;">(${p.filename})</span>
        </div>
        <div>
          <span class="page-status ${p.generation_status}">${p.generation_status}</span>
          ${p.token_usage ? `<span style="color: #64748b; margin-left: 8px; font-size: 12px;">${p.token_usage} tok</span>` : ''}
          ${p.generation_status === 'completed' ? `<a href="/sites/${businessId}/${p.filename}" target="_blank" style="color: #60a5fa; margin-left: 8px; font-size: 13px;">Open</a>` : ''}
        </div>
      </li>`).join('')
    : '<li style="color: #64748b;">Single-page site (no page records)</li>';

  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.onclick = e => { if (e.target === overlay) overlay.remove(); };
  overlay.innerHTML = `
    <div class="modal">
      <button class="close-btn" onclick="this.closest('.modal-overlay').remove()">&times;</button>
      <h3>${bizData.business.name} — Site Pages</h3>
      <div style="display: flex; gap: 12px; margin-bottom: 16px; font-size: 13px; color: #94a3b8;">
        <span>Type: <span class="badge badge-${site.site_type || 'single'}">${site.site_type || 'single'}</span></span>
        <span>Pages: ${site.page_count || 1}</span>
        <span>Tokens: ${site.total_tokens || '—'}</span>
        <span>Status: ${site.generation_status || 'completed'}</span>
      </div>
      <ul class="page-list">${pagesHtml}</ul>
      <div style="margin-top: 16px; display: flex; gap: 8px;">
        <a href="${API}/sites/${multiSite.id}/download" class="btn btn-primary" style="text-decoration: none; color: #fff; display: inline-block;">Download ZIP</a>
        <a href="/sites/${businessId}/index.html" target="_blank" class="btn btn-primary" style="background: #0d9488; text-decoration: none; color: #fff; display: inline-block;">Open Site</a>
      </div>
    </div>
  `;
  document.body.appendChild(overlay);
}

// Initial load + auto-refresh
refresh();
setInterval(refresh, 5000);
</script>
</body>
</html>"""
