"""Clean light executive dashboard and admin login UI for Google Maps Scraper Kit."""

LOGIN_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin Sign In · Maps Lead Studio</title>
<style nonce="{nonce}">
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --border: #e2e8f0;
    --ink: #0f172a;
    --muted: #64748b;
    --accent: #4f46e5;
    --accent-hover: #4338ca;
    --accent-soft: #eef2ff;
    --danger: #dc2626;
    --danger-bg: #fef2f2;
    --ok: #059669;
    --ok-bg: #ecfdf5;
    --warn: #d97706;
    --warn-bg: #fffbeb;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    min-height: 100vh;
    display: grid;
    place-items: center;
    padding: 24px;
    background: radial-gradient(circle at top right, #eef2ff 0%, #f8fafc 45%, #f1f5f9 100%);
    color: var(--ink);
    font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
  }}
  .card {{
    width: 100%;
    max-width: 410px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 1px 3px rgba(15, 23, 42, 0.04);
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 24px;
  }}
  .logo {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: linear-gradient(135deg, #4f46e5, #6366f1);
    color: #fff;
    display: grid;
    place-items: center;
    font-weight: 700;
    font-size: 16px;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25);
  }}
  .brand h1 {{ margin: 0; font-size: 18px; font-weight: 700; letter-spacing: -0.02em; }}
  .brand p {{ margin: 2px 0 0; font-size: 12.5px; color: var(--muted); }}
  label {{ display: block; font-size: 12.5px; font-weight: 600; color: #334155; margin: 0 0 6px; }}
  input {{
    width: 100%;
    padding: 10px 12px;
    border: 1px solid var(--border);
    border-radius: 9px;
    font: inherit;
    color: var(--ink);
    background: #fff;
    margin-bottom: 16px;
    transition: border-color .15s, box-shadow .15s;
  }}
  input:focus {{
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.14);
  }}
  button {{
    width: 100%;
    padding: 11px 16px;
    border: 0;
    border-radius: 9px;
    background: var(--accent);
    color: #fff;
    font: inherit;
    font-weight: 600;
    cursor: pointer;
    transition: background .15s, transform .05s;
  }}
  button:hover {{ background: var(--accent-hover); }}
  button:disabled {{ opacity: 0.65; cursor: wait; }}
  .err {{
    display: none;
    padding: 10px 12px;
    border-radius: 9px;
    background: var(--danger-bg);
    color: var(--danger);
    border: 1px solid #fecaca;
    font-size: 13px;
    margin-bottom: 16px;
  }}
  .err.show {{ display: block; }}
  .foot {{
    margin-top: 20px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
  }}
  .pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 9px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 11.5px;
  }}
  .pill.ok {{ background: var(--ok-bg); color: var(--ok); }}
  .pill.warn {{ background: var(--warn-bg); color: var(--warn); }}
</style>
</head>
<body>
  <main class="card">
    <div class="brand">
      <div class="logo" aria-hidden="true">M</div>
      <div>
        <h1>Maps Lead Studio</h1>
        <p>Admin Workspace · Google Maps Scraper Kit</p>
      </div>
    </div>
    <div id="err" class="err" role="alert"></div>
    <form id="login-form">
      <label for="username">Admin Username</label>
      <input id="username" name="username" autocomplete="username" value="admin" required autofocus>
      <label for="password">Password</label>
      <input id="password" name="password" type="password" autocomplete="current-password" placeholder="Enter password" required>
      <button id="submit-btn" type="submit">Sign in to Workspace</button>
    </form>
    <div class="foot">
      <span>v{version}</span>
      <span class="pill {mysql_cls}">{mysql_label}</span>
    </div>
  </main>
<script nonce="{nonce}">
(function () {{
  const form = document.getElementById('login-form');
  const err = document.getElementById('err');
  const btn = document.getElementById('submit-btn');
  form.addEventListener('submit', async (e) => {{
    e.preventDefault();
    err.classList.remove('show');
    btn.disabled = true;
    btn.textContent = 'Signing in...';
    try {{
      const res = await fetch('/api/v1/auth/login', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{
          username: document.getElementById('username').value.trim(),
          password: document.getElementById('password').value
        }})
      }});
      const data = await res.json().catch(() => ({{}}));
      if (!res.ok) {{
        err.textContent = data.message || 'Invalid credentials';
        err.classList.add('show');
        btn.disabled = false;
        btn.textContent = 'Sign in to Workspace';
        return;
      }}
      window.location.href = '/';
    }} catch (ex) {{
      err.textContent = 'Connection error. Please try again.';
      err.classList.add('show');
      btn.disabled = false;
      btn.textContent = 'Sign in to Workspace';
    }}
  }});
}})();
</script>
</body>
</html>
"""

DASHBOARD_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Maps Lead Studio · Executive Dashboard</title>
<style nonce="{nonce}">
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --border: #e2e8f0;
    --border-strong: #cbd5e1;
    --ink: #0f172a;
    --muted: #64748b;
    --accent: #4f46e5;
    --accent-hover: #4338ca;
    --accent-soft: #eef2ff;
    --ok: #059669;
    --ok-bg: #ecfdf5;
    --warn: #d97706;
    --warn-bg: #fffbeb;
    --danger: #dc2626;
    --danger-bg: #fef2f2;
    --wa: #16a34a;
    --wa-bg: #f0fdf4;
    --radius: 14px;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.03);
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}

  /* Topbar */
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 30;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
  }}
  .topbar-inner {{
    max-width: 1360px;
    margin: 0 auto;
    padding: 12px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; }}
  .logo {{
    width: 36px; height: 36px; border-radius: 10px;
    background: linear-gradient(135deg, #4f46e5, #6366f1);
    color: #fff; font-weight: 700; font-size: 15px;
    display: grid; place-items: center;
    box-shadow: 0 4px 10px rgba(79, 70, 229, 0.22);
  }}
  .brand-title {{ font-size: 16px; font-weight: 700; letter-spacing: -0.02em; margin: 0; }}
  .brand-sub {{ font-size: 12px; color: var(--muted); margin: 0; }}
  .nav-actions {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}

  .pill {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 5px 11px; border-radius: 999px;
    font-size: 12px; font-weight: 600; border: 1px solid transparent;
  }}
  .pill.ok {{ background: var(--ok-bg); color: var(--ok); border-color: #a7f3d0; }}
  .pill.warn {{ background: var(--warn-bg); color: var(--warn); border-color: #fde68a; }}
  .pill.neutral {{ background: var(--surface-2); color: #334155; border-color: var(--border); }}

  .btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    padding: 8px 14px; border-radius: 9px; font: inherit; font-weight: 600; font-size: 13px;
    cursor: pointer; border: 1px solid var(--border); background: var(--surface); color: var(--ink);
    transition: all .15s;
  }}
  .btn:hover {{ background: var(--surface-2); border-color: var(--border-strong); }}
  .btn-primary {{
    background: var(--accent); color: #fff; border-color: var(--accent);
    box-shadow: 0 2px 6px rgba(79, 70, 229, 0.22);
  }}
  .btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); }}
  .btn-primary:disabled {{ opacity: 0.65; cursor: wait; }}
  .btn-sm {{ padding: 5px 10px; font-size: 12px; border-radius: 7px; }}
  .btn-danger {{ color: var(--danger); border-color: #fecaca; background: #fff; }}
  .btn-danger:hover {{ background: var(--danger-bg); }}

  /* Layout */
  .wrap {{ max-width: 1360px; margin: 0 auto; padding: 24px; }}
  .banner {{
    display: none;
    align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 12px 16px; border-radius: 12px; margin-bottom: 20px;
    background: var(--warn-bg); border: 1px solid #fde68a; color: #92400e; font-size: 13px;
  }}
  .banner.show {{ display: flex; }}

  /* KPI Grid */
  .kpis {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }}
  @media (max-width: 900px) {{ .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  @media (max-width: 520px) {{ .kpis {{ grid-template-columns: 1fr; }} }}
  .kpi {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow);
  }}
  .kpi-label {{ font-size: 12px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi-val {{ font-size: 28px; font-weight: 700; letter-spacing: -0.03em; margin: 6px 0 2px; color: var(--ink); }}
  .kpi-sub {{ font-size: 12px; color: var(--muted); }}

  /* Main 2-col */
  .grid-main {{
    display: grid;
    grid-template-columns: 430px 1fr;
    gap: 20px;
    align-items: start;
    margin-bottom: 24px;
  }}
  @media (max-width: 1024px) {{ .grid-main {{ grid-template-columns: 1fr; }} }}

  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
  }}
  .card-head {{
    padding: 16px 20px;
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
  }}
  .card-head h2 {{ margin: 0; font-size: 15px; font-weight: 700; letter-spacing: -0.01em; }}
  .card-body {{ padding: 20px; }}

  /* Form */
  .field {{ margin-bottom: 14px; position: relative; }}
  .field label {{ display: block; font-size: 12.5px; font-weight: 600; color: #334155; margin-bottom: 5px; }}
  .field input, .field select, .field textarea {{
    width: 100%; padding: 9px 12px; border: 1px solid var(--border); border-radius: 9px;
    font: inherit; color: var(--ink); background: #fff;
  }}
  .field input:focus, .field select:focus, .field textarea:focus {{
    outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);
  }}
  .row-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 16px; }}
  .chip {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 11px; border-radius: 9px; border: 1px solid var(--border);
    background: var(--bg); font-size: 12.5px; font-weight: 500; cursor: pointer;
    user-select: none;
  }}
  .chip input {{ width: auto; margin: 0; accent-color: var(--accent); }}
  .ac-list {{
    position: absolute; left: 0; right: 0; top: 100%; z-index: 40;
    background: #fff; border: 1px solid var(--border); border-radius: 10px;
    margin-top: 4px; box-shadow: 0 12px 24px rgba(15, 23, 42, 0.1);
    max-height: 220px; overflow-y: auto;
  }}
  .ac-item {{
    padding: 8px 12px; cursor: pointer; font-size: 13px; display: flex; justify-content: space-between;
  }}
  .ac-item:hover {{ background: var(--accent-soft); color: var(--accent); }}
  .msg {{ margin-top: 10px; font-size: 13px; font-weight: 500; }}
  .msg.err {{ color: var(--danger); }}
  .msg.ok {{ color: var(--ok); }}

  /* Jobs */
  .jobs-list {{ display: flex; flex-direction: column; gap: 12px; }}
  .job-item {{
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    background: #fff;
    transition: border-color .15s;
  }}
  .job-item:hover {{ border-color: var(--border-strong); }}
  .job-top {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
  .job-title {{ font-weight: 700; font-size: 14px; color: var(--ink); }}
  .job-meta {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .job-actions {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }}
  .bar {{
    height: 6px; background: var(--surface-2); border-radius: 999px; overflow: hidden; margin-top: 10px;
  }}
  .bar-fill {{ height: 100%; background: var(--accent); transition: width .3s ease; }}
  .status-pill {{
    padding: 3px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 600; text-transform: capitalize;
  }}
  .st-ok {{ background: var(--ok-bg); color: var(--ok); }}
  .st-working {{ background: var(--accent-soft); color: var(--accent); }}
  .st-pending {{ background: var(--warn-bg); color: var(--warn); }}
  .st-failed {{ background: var(--danger-bg); color: var(--danger); }}

  /* Leads Table */
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
    margin-bottom: 14px;
  }}
  .search-box {{ flex: 1; min-width: 240px; max-width: 420px; }}
  .search-box input {{
    width: 100%; padding: 8px 12px; border: 1px solid var(--border); border-radius: 9px; font: inherit;
  }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .table-wrap {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 11px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; text-align: left; }}
  th {{
    background: var(--surface-2); color: #475569; font-weight: 600; font-size: 11.5px;
    text-transform: uppercase; letter-spacing: 0.04em; padding: 10px 14px; border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }}
  td {{ padding: 11px 14px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  tr:last-child td {{ border-bottom: 0; }}
  tr:hover td {{ background: #f8fafc; }}
  .biz-name {{ font-weight: 600; color: var(--ink); }}
  .biz-cat {{ display: inline-block; font-size: 11px; color: var(--accent); background: var(--accent-soft); padding: 1px 7px; border-radius: 999px; margin-top: 3px; }}
  .biz-addr {{ font-size: 12px; color: var(--muted); margin-top: 3px; max-width: 280px; }}
  .wa-badge {{
    display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 8px; border-radius: 7px; background: var(--wa-bg); color: var(--wa);
    font-weight: 600; font-size: 12px; border: 1px solid #bbf7d0; white-space: nowrap;
  }}
  .soc-links {{ display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }}
  .soc-tag {{
    font-size: 11px; font-weight: 600; padding: 2px 6px; border-radius: 5px;
    background: var(--surface-2); color: #334155; border: 1px solid var(--border);
  }}
  .pager {{
    display: flex; align-items: center; justify-content: space-between; margin-top: 14px;
    font-size: 12.5px; color: var(--muted);
  }}
  .empty {{ text-align: center; padding: 36px 16px; color: var(--muted); }}
  details summary {{ cursor: pointer; font-size: 12.5px; font-weight: 600; color: var(--muted); margin-bottom: 10px; }}
</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <div class="logo" aria-hidden="true">M</div>
        <div>
          <h1 class="brand-title">Maps Lead Studio</h1>
          <p class="brand-sub">Executive Google Maps &amp; MySQL Lead Workspace · v{version}</p>
        </div>
      </div>
      <div class="nav-actions">
        <span id="mysql-pill" class="pill warn">Checking MySQL...</span>
        <button id="reconnect-btn" class="btn btn-sm" type="button" hidden>Reconnect MySQL</button>
        <span class="pill neutral" id="admin-pill">Admin</span>
        <button id="logout-btn" class="btn btn-sm" type="button">Sign out</button>
      </div>
    </div>
  </header>

  <main class="wrap">
    <div id="mysql-banner" class="banner">
      <div>
        <strong>MySQL not connected:</strong> <span id="mysql-err"></span>
        — Update <code>MYSQL_HOST</code>, <code>MYSQL_USER</code>, <code>MYSQL_PASSWORD</code>, and <code>MYSQL_DATABASE</code> in <code>.env</code>, then click Reconnect. Scrapes still run locally in SQLite/CSV meanwhile.
      </div>
      <button id="banner-reconnect" class="btn btn-sm btn-primary" type="button">Reconnect MySQL</button>
    </div>

    <section class="kpis" aria-label="Database summary">
      <div class="kpi"><div class="kpi-label">Total Leads</div><div class="kpi-val" id="k-leads">0</div><div class="kpi-sub">Stored in workspace</div></div>
      <div class="kpi"><div class="kpi-label">Phones &amp; Mobile</div><div class="kpi-val" id="k-phone">0</div><div class="kpi-sub">Maps + website fallback</div></div>
      <div class="kpi"><div class="kpi-label">WhatsApp Numbers</div><div class="kpi-val" id="k-wa">0</div><div class="kpi-sub">Direct wa.me / labeled</div></div>
      <div class="kpi"><div class="kpi-label">Emails Found</div><div class="kpi-val" id="k-email">0</div><div class="kpi-sub">Across <span id="k-jobs">0</span> jobs</div></div>
    </section>

    <section class="grid-main">
      <div class="card">
        <div class="card-head">
          <h2>New Scrape Job</h2>
          <span class="pill neutral">Local Chrome Engine</span>
        </div>
        <div class="card-body">
          <form id="job-form">
            <div class="field">
              <label for="what">Business Type / Keyword</label>
              <input id="what" list="types" placeholder="e.g. coffee shops, dentists, plumbers" required>
              <datalist id="types"></datalist>
            </div>
            <div class="field">
              <label for="where">City or Coordinates</label>
              <input id="where" placeholder="e.g. Austin, TX or 30.2672,-97.7431" autocomplete="off" required>
              <div id="ac" class="ac-list" hidden></div>
            </div>
            <div class="row-2">
              <div class="field">
                <label for="depth">Depth (batches of ~20)</label>
                <input id="depth" type="number" min="1" max="20" value="2">
              </div>
              <div class="field">
                <label for="grid">City Grid (1 = single)</label>
                <input id="grid" type="number" min="1" max="10" value="1">
              </div>
            </div>
            <div class="row-2">
              <div class="field">
                <label for="status-filter">Business Status</label>
                <select id="status-filter">
                  <option value="all">All (Active &amp; Closed)</option>
                  <option value="active">Active Only (Exclude Closed)</option>
                  <option value="closed">Closed Only (Perm. / Temp.)</option>
                </select>
              </div>
              <div class="field">
                <label for="category-filter">Category / Tag Filter</label>
                <input id="category-filter" placeholder="e.g. cafe, bakery, salon">
              </div>
            </div>
            <div class="chips">
              <label class="chip"><input type="checkbox" id="email" checked> Emails</label>
              <label class="chip"><input type="checkbox" id="socials" checked> Socials + WhatsApp</label>
              <label class="chip"><input type="checkbox" id="scrape-socials"> Scrape IG/FB/LI Data</label>
              <label class="chip"><input type="checkbox" id="browser-sites"> Playwright sites</label>
              <label class="chip"><input type="checkbox" id="verify"> Verify emails</label>
              <label class="chip"><input type="checkbox" id="deep-scan"> Deep scan</label>
            </div>
            <details>
              <summary>Advanced options (reviews, proxies, max time)</summary>
              <div class="row-2">
                <div class="field">
                  <label for="reviews-max">Reviews per place (0–5)</label>
                  <input id="reviews-max" type="number" min="0" max="5" value="0">
                </div>
                <div class="field">
                  <label for="max-time">Max seconds</label>
                  <input id="max-time" type="number" min="60" max="7200" value="600">
                </div>
              </div>
              <div class="field">
                <label for="proxies">Proxies (one per line, optional)</label>
                <textarea id="proxies" rows="2" placeholder="http://user:pass@host:port"></textarea>
              </div>
            </details>
            <button id="start-btn" class="btn btn-primary" type="submit" style="width:100%">Start Scrape Job</button>
            <div id="form-msg" class="msg"></div>
          </form>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <h2>Scrape Jobs</h2>
          <button id="refresh-jobs" class="btn btn-sm" type="button">Refresh</button>
        </div>
        <div class="card-body">
          <div id="jobs-list" class="jobs-list">
            <div class="empty">Loading jobs...</div>
          </div>
        </div>
      </div>
    </section>

    <section class="card">
      <div class="card-head">
        <h2>MySQL Leads Explorer</h2>
        <div class="filters">
          <select id="filter-job" class="btn btn-sm">
            <option value="">All Jobs</option>
          </select>
          <select id="filter-status" class="btn btn-sm">
            <option value="all">All Statuses</option>
            <option value="active">Active Only</option>
            <option value="closed">Closed Only</option>
          </select>
          <input id="filter-category" class="btn btn-sm" placeholder="Tag / Category..." style="width:150px">
          <label class="chip"><input type="checkbox" id="f-phone"> Has Phone</label>
          <label class="chip"><input type="checkbox" id="f-wa"> Has WhatsApp</label>
          <label class="chip"><input type="checkbox" id="f-email"> Has Email</label>
        </div>
      </div>
      <div class="card-body">
        <div class="toolbar">
          <div class="search-box">
            <input id="lead-search" type="search" placeholder="Search business name, category, phone, WhatsApp, email, address...">
          </div>
          <span id="lead-count" class="pill neutral">0 leads</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Business</th>
                <th>Phone / Mobile</th>
                <th>WhatsApp</th>
                <th>Email</th>
                <th>Website &amp; Socials</th>
                <th>Rating</th>
              </tr>
            </thead>
            <tbody id="leads-body">
              <tr><td colspan="6" class="empty">Loading leads...</td></tr>
            </tbody>
          </table>
        </div>
        <div class="pager">
          <span id="pager-info">Showing 0</span>
          <div class="filters">
            <button id="prev-page" class="btn btn-sm" type="button" disabled>Previous</button>
            <button id="next-page" class="btn btn-sm" type="button" disabled>Next</button>
          </div>
        </div>
      </div>
    </section>
  </main>

<script nonce="{nonce}">
(function () {{
  const $ = (id) => document.getElementById(id);
  const TYPES = {types};
  const dl = $('types');
  if (Array.isArray(TYPES)) {{
    for (const t of TYPES) {{
      const o = document.createElement('option');
      o.value = t;
      dl.appendChild(o);
    }}
  }}

  let pickedCoord = null;
  let pageOffset = 0;
  const pageLimit = 50;
  let totalLeads = 0;
  let searchTimer = null;

  async function api(url, opts) {{
    const r = await fetch(url, opts);
    if (r.status === 401) {{
      window.location.href = '/login';
      throw new Error('Unauthorized');
    }}
    return r;
  }}

  async function loadMe() {{
    try {{
      const r = await api('/api/v1/auth/me');
      const d = await r.json();
      $('admin-pill').textContent = 'Admin: ' + (d.username || 'admin');
      updateMysqlStatus(d.mysql);
    }} catch (e) {{}}
  }}

  function updateMysqlStatus(m) {{
    const pill = $('mysql-pill');
    const banner = $('mysql-banner');
    const recBtn = $('reconnect-btn');
    if (m && m.connected) {{
      pill.className = 'pill ok';
      pill.textContent = 'MySQL: ' + m.database;
      pill.title = m.host + ':' + m.port;
      banner.classList.remove('show');
      recBtn.hidden = true;
    }} else {{
      pill.className = 'pill warn';
      pill.textContent = 'MySQL Disconnected';
      $('mysql-err').textContent = (m && m.error) ? m.error : 'Not connected';
      banner.classList.add('show');
      recBtn.hidden = false;
    }}
  }}

  async function reconnectMysql() {{
    const r = await api('/api/v1/mysql/reconnect', {{method: 'POST'}});
    const d = await r.json();
    updateMysqlStatus(d.mysql);
    loadStats();
    loadLeads();
  }}
  $('reconnect-btn').addEventListener('click', reconnectMysql);
  $('banner-reconnect').addEventListener('click', reconnectMysql);

  $('logout-btn').addEventListener('click', async () => {{
    await fetch('/api/v1/auth/logout', {{method: 'POST'}});
    window.location.href = '/login';
  }});

  // City autocomplete
  let acTimer = null;
  $('where').addEventListener('input', () => {{
    pickedCoord = null;
    const q = $('where').value.trim();
    clearTimeout(acTimer);
    if (q.length < 2 || /^-?\d+(\.\d+)?\s*,\s*-?\d+/.test(q)) {{
      $('ac').hidden = true;
      return;
    }}
    acTimer = setTimeout(async () => {{
      try {{
        const r = await api('/api/v1/cities?q=' + encodeURIComponent(q));
        const list = await r.json();
        const box = $('ac');
        box.replaceChildren();
        if (!Array.isArray(list) || !list.length) {{ box.hidden = true; return; }}
        for (const c of list.slice(0, 8)) {{
          const div = document.createElement('div');
          div.className = 'ac-item';
          const name = document.createElement('span');
          name.textContent = c.label || c.name;
          const coords = document.createElement('span');
          coords.textContent = c.lat.toFixed(2) + ', ' + c.lon.toFixed(2);
          div.append(name, coords);
          div.addEventListener('click', () => {{
            $('where').value = c.label || c.name;
            pickedCoord = {{lat: c.lat, lon: c.lon, radius: c.radius || 10000}};
            box.hidden = true;
          }});
          box.appendChild(div);
        }}
        box.hidden = false;
      }} catch (e) {{}}
    }}, 180);
  }});
  document.addEventListener('click', (e) => {{
    if (!e.target.closest('.field')) $('ac').hidden = true;
  }});

  $('job-form').addEventListener('submit', async (e) => {{
    e.preventDefault();
    const msg = $('form-msg');
    msg.textContent = '';
    msg.className = 'msg';
    const what = $('what').value.trim();
    const where = $('where').value.trim();
    const btn = $('start-btn');
    btn.disabled = true;
    btn.textContent = 'Starting...';
    try {{
      let lat = 0, lon = 0, radius = 10000;
      const cm = where.match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
      if (cm) {{
        lat = parseFloat(cm[1]); lon = parseFloat(cm[2]);
      }} else if (pickedCoord) {{
        lat = pickedCoord.lat; lon = pickedCoord.lon; radius = pickedCoord.radius;
      }} else {{
        const r = await api('/api/v1/cities?q=' + encodeURIComponent(where));
        const list = await r.json();
        if (!Array.isArray(list) || !list.length) {{
          throw new Error('City not found in local index. Enter coordinates (lat,lon) or pick a suggested city.');
        }}
        lat = list[0].lat; lon = list[0].lon; radius = list[0].radius || 10000;
      }}
      const depth = parseInt($('depth').value || '2', 10);
      const grid = parseInt($('grid').value || '1', 10);
      const proxies = $('proxies').value.split(/\\r?\\n/).map(s => s.trim()).filter(Boolean);
      const payload = {{
        name: what + ' in ' + where,
        keywords: [what + ' in ' + where],
        lang: 'en',
        lat: lat,
        lon: lon,
        zoom: 13,
        radius: radius,
        depth: depth,
        grid: grid,
        deep_scan: $('deep-scan').checked,
        email: $('email').checked,
        socials: $('socials').checked,
        scrape_socials: $('scrape-socials').checked,
        status_filter: $('status-filter').value,
        category_filter: $('category-filter').value.trim(),
        browser_sites: $('browser-sites').checked,
        verify_emails: $('verify').checked,
        reviews_max: parseInt($('reviews-max').value || '0', 10),
        max_time: parseInt($('max-time').value || '600', 10),
        proxies: proxies
      }};
      const res = await api('/api/v1/jobs', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify(payload)
      }});
      const d = await res.json();
      if (!res.ok) throw new Error(d.message || 'Failed to start job');
      msg.textContent = 'Job started (' + d.id.slice(0, 8) + ')';
      msg.className = 'msg ok';
      loadJobs();
    }} catch (ex) {{
      msg.textContent = ex.message || 'Error starting job';
      msg.className = 'msg err';
    }} finally {{
      btn.disabled = false;
      btn.textContent = 'Start Scrape Job';
    }}
  }});

  async function loadStats() {{
    try {{
      const r = await api('/api/v1/stats');
      const s = await r.json();
      $('k-leads').textContent = (s.total_leads || 0).toLocaleString();
      $('k-phone').textContent = (s.with_phone || 0).toLocaleString();
      $('k-wa').textContent = (s.with_whatsapp || 0).toLocaleString();
      $('k-email').textContent = (s.with_email || 0).toLocaleString();
      $('k-jobs').textContent = (s.total_jobs || 0).toLocaleString();
    }} catch (e) {{}}
  }}

  async function loadJobs() {{
    try {{
      const r = await api('/api/v1/jobs');
      const list = await r.json();
      const box = $('jobs-list');
      const sel = $('filter-job');
      const prevSel = sel.value;
      sel.replaceChildren();
      const optAll = document.createElement('option');
      optAll.value = ''; optAll.textContent = 'All Jobs';
      sel.appendChild(optAll);

      if (!Array.isArray(list) || !list.length) {{
        box.innerHTML = '<div class="empty">No scrape jobs yet. Start one on the left.</div>';
        return;
      }}
      box.replaceChildren();
      for (const j of list) {{
        const opt = document.createElement('option');
        opt.value = j.ID;
        opt.textContent = j.Name + ' (' + j.Status + ')';
        sel.appendChild(opt);

        const item = document.createElement('div');
        item.className = 'job-item';
        const top = document.createElement('div');
        top.className = 'job-top';
        const left = document.createElement('div');
        const title = document.createElement('div');
        title.className = 'job-title';
        title.textContent = j.Name;
        const meta = document.createElement('div');
        meta.className = 'job-meta';
        const p = j.Progress || {{}};
        const places = p.places || 0;
        meta.textContent = (j.Date || '').slice(0, 19).replace('T', ' ') + ' · ' + places + ' places · ' + (p.stage || j.Status);
        left.append(title, meta);

        const st = document.createElement('span');
        st.className = 'status-pill st-' + (j.Status || 'pending');
        st.textContent = j.Status;
        top.append(left, st);
        item.appendChild(top);

        if (j.Status === 'working' || j.Status === 'pending') {{
          const bar = document.createElement('div');
          bar.className = 'bar';
          const fill = document.createElement('div');
          fill.className = 'bar-fill';
          fill.style.width = (p.percent || (j.Status === 'working' ? 20 : 5)) + '%';
          bar.appendChild(fill);
          item.appendChild(bar);
        }}
        if (j.Error) {{
          const er = document.createElement('div');
          er.className = 'msg err';
          er.textContent = j.Error;
          item.appendChild(er);
        }}

        const acts = document.createElement('div');
        acts.className = 'job-actions';
        const btnView = document.createElement('button');
        btnView.className = 'btn btn-sm';
        btnView.type = 'button';
        btnView.textContent = 'View in Table';
        btnView.addEventListener('click', () => {{
          $('filter-job').value = j.ID;
          pageOffset = 0;
          loadLeads();
        }});
        acts.appendChild(btnView);

        for (const [label, fmt] of [['Leads CSV', 'leads'], ['Full CSV', 'csv'], ['JSON', 'json']]) {{
          const a = document.createElement('a');
          a.className = 'btn btn-sm';
          a.href = '/api/v1/jobs/' + encodeURIComponent(j.ID) + '/download?format=' + fmt;
          a.textContent = label;
          acts.appendChild(a);
        }}

        const btnEnrich = document.createElement('button');
        btnEnrich.className = 'btn btn-sm';
        btnEnrich.type = 'button';
        btnEnrich.textContent = 'Scrape IG/FB/LI';
        btnEnrich.addEventListener('click', async () => {{
          btnEnrich.disabled = true;
          btnEnrich.textContent = 'Scraping...';
          try {{
            await api('/api/v1/jobs/' + encodeURIComponent(j.ID) + '/enrich-socials', {{method: 'POST'}});
            loadLeads();
          }} finally {{
            btnEnrich.disabled = false;
            btnEnrich.textContent = 'Scrape IG/FB/LI';
          }}
        }});
        acts.appendChild(btnEnrich);

        const btnDel = document.createElement('button');
        btnDel.className = 'btn btn-sm btn-danger';
        btnDel.type = 'button';
        btnDel.textContent = 'Delete';
        btnDel.addEventListener('click', async () => {{
          await api('/api/v1/jobs/' + encodeURIComponent(j.ID), {{method: 'DELETE'}});
          loadJobs(); loadStats(); loadLeads();
        }});
        acts.appendChild(btnDel);
        item.appendChild(acts);
        box.appendChild(item);
      }}
      sel.value = prevSel;
    }} catch (e) {{}}
  }}
  $('refresh-jobs').addEventListener('click', () => {{ loadJobs(); loadStats(); loadLeads(); }});

  async function loadLeads() {{
    const q = $('lead-search').value.trim();
    const jobId = $('filter-job').value;
    const params = new URLSearchParams({{
      q: q,
      job_id: jobId,
      status_filter: $('filter-status').value,
      category: $('filter-category').value.trim(),
      has_phone: $('f-phone').checked ? '1' : '0',
      has_whatsapp: $('f-wa').checked ? '1' : '0',
      has_email: $('f-email').checked ? '1' : '0',
      limit: String(pageLimit),
      offset: String(pageOffset)
    }});
    try {{
      const r = await api('/api/v1/leads?' + params.toString());
      const d = await r.json();
      const items = d.items || [];
      totalLeads = d.total || 0;
      $('lead-count').textContent = totalLeads.toLocaleString() + ' leads';
      const body = $('leads-body');
      body.replaceChildren();
      if (!items.length) {{
        body.innerHTML = '<tr><td colspan="6" class="empty">No matching leads found yet.</td></tr>';
      }} else {{
        for (const row of items) {{
          const tr = document.createElement('tr');

          // Business
          const tdBiz = document.createElement('td');
          const bName = document.createElement('div');
          bName.className = 'biz-name';
          bName.textContent = row.title || '—';
          tdBiz.appendChild(bName);
          if (row.category) {{
            const cat = document.createElement('span');
            cat.className = 'biz-cat';
            cat.textContent = row.category;
            tdBiz.appendChild(cat);
          }}
          const bst = row.business_status || row.status || '';
          if (bst) {{
            const isClosed = /permanently closed|temporarily closed/i.test(bst);
            const stEl = document.createElement('span');
            stEl.className = 'biz-cat';
            stEl.style.marginLeft = '4px';
            stEl.style.background = isClosed ? '#fef2f2' : '#ecfdf5';
            stEl.style.color = isClosed ? '#dc2626' : '#059669';
            stEl.textContent = isClosed ? 'Closed' : 'Active';
            stEl.title = bst;
            tdBiz.appendChild(stEl);
          }}
          if (row.address) {{
            const addr = document.createElement('div');
            addr.className = 'biz-addr';
            addr.textContent = row.address;
            tdBiz.appendChild(addr);
          }}

          // Phone
          const tdPh = document.createElement('td');
          if (row.phone) {{
            const a = document.createElement('a');
            a.href = 'tel:' + row.phone.replace(/\s+/g, '');
            a.textContent = row.phone;
            tdPh.appendChild(a);
          }} else {{
            tdPh.textContent = '—';
          }}

          // WhatsApp
          const tdWa = document.createElement('td');
          if (row.whatsapp) {{
            const digits = row.whatsapp.replace(/\D/g, '');
            const a = document.createElement('a');
            a.className = 'wa-badge';
            a.href = 'https://wa.me/' + digits;
            a.target = '_blank';
            a.rel = 'noopener noreferrer';
            a.textContent = row.whatsapp;
            tdWa.appendChild(a);
          }} else {{
            tdWa.textContent = '—';
          }}

          // Email
          const tdEm = document.createElement('td');
          if (row.emails) {{
            const first = row.emails.split(',')[0].trim();
            const a = document.createElement('a');
            a.href = 'mailto:' + first;
            a.textContent = row.emails;
            tdEm.appendChild(a);
          }} else {{
            tdEm.textContent = '—';
          }}

          // Website + Socials
          const tdWeb = document.createElement('td');
          if (row.website) {{
            const a = document.createElement('a');
            a.href = row.website.startsWith('http') ? row.website : 'https://' + row.website;
            a.target = '_blank';
            a.rel = 'noopener noreferrer';
            a.textContent = row.website.replace(/^https?:\/\/(www\.)?/, '').slice(0, 32);
            tdWeb.appendChild(a);
          }}
          const socs = ['instagram', 'facebook', 'linkedin', 'tiktok', 'youtube', 'x'];
          const socWrap = document.createElement('div');
          socWrap.className = 'soc-links';
          for (const s of socs) {{
            if (row[s]) {{
              const a = document.createElement('a');
              a.className = 'soc-tag';
              a.href = row[s];
              a.target = '_blank';
              a.rel = 'noopener noreferrer';
              let label = s.toUpperCase().slice(0, 2);
              if (s === 'instagram' && row.ig_followers) label += ' ' + row.ig_followers;
              if (s === 'facebook' && row.fb_followers) label += ' ' + row.fb_followers;
              if (s === 'linkedin' && row.li_followers) label += ' ' + row.li_followers;
              a.textContent = label;
              a.title = row[s] + (s === 'instagram' && row.ig_bio ? ' — ' + row.ig_bio : '') + (s === 'facebook' && row.fb_bio ? ' — ' + row.fb_bio : '') + (s === 'linkedin' && row.li_bio ? ' — ' + row.li_bio : '');
              socWrap.appendChild(a);
            }}
          }}
          if (socWrap.childNodes.length) tdWeb.appendChild(socWrap);
          if (!row.website && !socWrap.childNodes.length) tdWeb.textContent = '—';

          // Rating
          const tdRt = document.createElement('td');
          tdRt.textContent = row.review_rating ? (row.review_rating + ' ★ (' + (row.review_count || '0') + ')') : '—';

          tr.append(tdBiz, tdPh, tdWa, tdEm, tdWeb, tdRt);
          body.appendChild(tr);
        }}
      }}
      const from = totalLeads ? pageOffset + 1 : 0;
      const to = Math.min(pageOffset + items.length, totalLeads);
      $('pager-info').textContent = 'Showing ' + from + '–' + to + ' of ' + totalLeads;
      $('prev-page').disabled = pageOffset <= 0;
      $('next-page').disabled = pageOffset + pageLimit >= totalLeads;
    }} catch (e) {{}}
  }}

  $('lead-search').addEventListener('input', () => {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {{ pageOffset = 0; loadLeads(); }}, 220);
  }});
  for (const id of ['filter-job', 'filter-status', 'f-phone', 'f-wa', 'f-email']) {{
    $(id).addEventListener('change', () => {{ pageOffset = 0; loadLeads(); }});
  }}
  $('filter-category').addEventListener('input', () => {{
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {{ pageOffset = 0; loadLeads(); }}, 220);
  }});
  $('prev-page').addEventListener('click', () => {{
    pageOffset = Math.max(0, pageOffset - pageLimit);
    loadLeads();
  }});
  $('next-page').addEventListener('click', () => {{
    pageOffset += pageLimit;
    loadLeads();
  }});

  loadMe();
  loadStats();
  loadJobs();
  loadLeads();
  setInterval(() => {{ loadJobs(); loadStats(); }}, 4000);
}})();
</script>
</body>
</html>
"""
