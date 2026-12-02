const STORAGE_KEY = "automystics.erpnext.workspace";
const ACCENTS = ["#0f766e", "#1d4ed8", "#9a3412", "#7c3aed", "#0f766e"];

const NAV = [
  { group: "Workspace", items: [
    { id: "home", label: "Home" },
    { id: "projects", label: "Projects" },
    { id: "tasks", label: "Tasks" },
  ]},
  { group: "Operations", items: [
    { id: "selling", label: "Selling" },
    { id: "buying", label: "Buying" },
    { id: "stock", label: "Stock" },
    { id: "manufacturing", label: "Manufacturing" },
  ]},
  { group: "Back office", items: [
    { id: "accounting", label: "Accounting" },
    { id: "hr", label: "HR & Payroll" },
    { id: "settings", label: "Customise" },
  ]},
];

const state = {
  route: "home",
  projectTab: "overview",
  settings: loadSettings(),
  assets: null,
  modules: null,
  toastTimer: null,
};

function loadSettings() {
  try {
    return {
      company: "Automystics Workspace",
      tagline: "Calm ERP for teams that ship",
      accent: "#0f766e",
      locale: "en-US",
      ...JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}"),
    };
  } catch {
    return {
      company: "Automystics Workspace",
      tagline: "Calm ERP for teams that ship",
      accent: "#0f766e",
      locale: "en-US",
    };
  }
}

function saveSettings() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state.settings));
  applyTheme();
  toast("Customisation saved");
  render();
}

function applyTheme() {
  document.documentElement.style.setProperty("--accent", state.settings.accent);
  document.documentElement.style.setProperty(
    "--accent-soft",
    `color-mix(in srgb, ${state.settings.accent} 18%, white)`
  );
  document.documentElement.style.setProperty(
    "--accent-ink",
    `color-mix(in srgb, ${state.settings.accent} 70%, black)`
  );
  document.title = `${state.settings.company} · ERPNext`;
}

function toast(message) {
  const el = document.querySelector("#toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => el.classList.remove("show"), 2200);
}

function initials(name) {
  return String(name || "A")
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || "")
    .join("");
}

function badgeClass(status) {
  const value = String(status || "").toLowerCase();
  if (/(paid|ok|active|present|submitted|completed)/.test(value)) return "ok";
  if (/(overdue|unpaid|blocked|danger)/.test(value)) return "danger";
  if (/(pending|draft|low|warn|risk|leave|partial|to )/.test(value)) return "warn";
  return "";
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Failed to load ${url}`);
  return response.json();
}

function navigate(route) {
  state.route = route;
  history.replaceState({}, "", `#${route}`);
  render();
}

function renderShell(content) {
  const root = document.querySelector("#app");
  root.innerHTML = `
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">${initials(state.settings.company)}</div>
        <strong>${escapeHtml(state.settings.company)}</strong>
        <span>${escapeHtml(state.settings.tagline)}</span>
      </div>
      <nav class="nav">
        ${NAV.map((group) => `
          <div class="nav-label">${group.group}</div>
          ${group.items.map((item) => `
            <button type="button" data-route="${item.id}" class="${state.route === item.id ? "active" : ""}">
              <span class="dot"></span>${item.label}
            </button>
          `).join("")}
        `).join("")}
      </nav>
      <div class="sidebar-foot">Signed in as Administrator<br />Friendly desk mode</div>
    </aside>
    <main class="main">${content}</main>
  `;
  root.querySelectorAll("[data-route]").forEach((button) => {
    button.addEventListener("click", () => navigate(button.dataset.route));
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function modulePanel(key) {
  const data = state.modules[key];
  if (!data) return `<div class="card"><p>Module fixture missing.</p></div>`;
  return `
    <div class="topbar">
      <div>
        <h1>${escapeHtml(data.title)}</h1>
        <p>${escapeHtml(data.blurb)}</p>
      </div>
      <div class="top-actions">
        ${data.actions.map((action, index) => `
          <button class="btn ${index === 0 ? "primary" : ""}" data-action="${escapeHtml(action)}">${escapeHtml(action)}</button>
        `).join("")}
      </div>
    </div>
    <div class="grid kpis" style="margin-bottom:16px">
      ${data.kpis.map((kpi) => `
        <article class="card">
          <h3>${escapeHtml(kpi.label)}</h3>
          <div class="value">${escapeHtml(kpi.value)}</div>
          <div class="hint">${escapeHtml(kpi.hint)}</div>
        </article>
      `).join("")}
    </div>
    <section class="panel">
      <div class="panel-head"><h2>Ready to work</h2></div>
      <div class="panel-body">
        <table class="table">
          <thead>
            <tr>${data.columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr>
          </thead>
          <tbody>
            ${data.rows.map((row) => `
              <tr>
                <td><strong>${escapeHtml(row.name)}</strong></td>
                <td>${escapeHtml(row.party)}</td>
                <td><span class="badge ${badgeClass(row.status)}">${escapeHtml(row.status)}</span></td>
                <td>${escapeHtml(row.amount)}</td>
                <td>${escapeHtml(row.due)}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </section>
  `;
}

function homeView() {
  return `
    <div class="home-hero">
      <section class="story">
        <h2>Run the business without fighting the desk.</h2>
        <p>
          ${escapeHtml(state.settings.company)} keeps Projects, Selling, Buying, Stock,
          Manufacturing, Accounting and HR in one calm place — with the Project overview and
          costing islands ready for Harbour warehouse fit-out.
        </p>
        <div class="cta">
          <button class="btn primary" data-route-jump="projects">Open Projects</button>
          <button class="btn" data-route-jump="settings">Customise branding</button>
        </div>
      </section>
      <section class="card">
        <h3>Today</h3>
        <div class="value">4 modules need a look</div>
        <div class="hint">1 overdue task · 3 purchase receipts · 9 bank lines · 5 expense claims</div>
        <div style="margin-top:16px;display:grid;gap:8px">
          <button class="btn" data-route-jump="tasks">Clear overdue tasks</button>
          <button class="btn" data-route-jump="buying">Review purchase orders</button>
          <button class="btn" data-route-jump="accounting">Finish bank reconciliation</button>
        </div>
      </section>
    </div>
    <div class="grid kpis">
      ${[
        ["Projects on track", "8", "Including Harbour warehouse"],
        ["Cash collected", "$186k", "This project billed to date"],
        ["Open work orders", "4", "Shop floor is moving"],
        ["People present", "25 / 28", "3 on leave today"],
      ].map(([label, value, hint]) => `
        <article class="card">
          <h3>${label}</h3>
          <div class="value">${value}</div>
          <div class="hint">${hint}</div>
        </article>
      `).join("")}
    </div>
  `;
}

function settingsView() {
  return `
    <div class="topbar">
      <div>
        <h1>Customise</h1>
        <p>Make the workspace feel like yours. Changes stay on this browser.</p>
      </div>
    </div>
    <form class="settings-form panel" id="settings-form" style="padding:18px">
      <label>Company name
        <input name="company" value="${escapeHtml(state.settings.company)}" required />
      </label>
      <label>Tagline
        <input name="tagline" value="${escapeHtml(state.settings.tagline)}" required />
      </label>
      <label>Accent colour
        <div class="swatches">
          ${ACCENTS.map((color) => `
            <button type="button" class="swatch ${state.settings.accent === color ? "active" : ""}" data-accent="${color}" style="background:${color}" aria-label="Accent ${color}"></button>
          `).join("")}
        </div>
      </label>
      <label>Locale
        <select name="locale">
          ${["en-US", "en-IN", "en-GB"].map((locale) => `
            <option value="${locale}" ${state.settings.locale === locale ? "selected" : ""}>${locale}</option>
          `).join("")}
        </select>
      </label>
      <div style="display:flex;gap:8px">
        <button class="btn primary" type="submit">Save customisation</button>
        <button class="btn ghost" type="button" id="reset-settings">Reset</button>
      </div>
    </form>
  `;
}

function projectsView() {
  const tabs = [
    ["overview", "Overview"],
    ["costing", "Costing"],
  ];
  return `
    <div class="topbar">
      <div>
        <h1>Harbour warehouse fit-out</h1>
        <p>PROJ-0001 · Northwind Traders · 1 Nov – 19 Dec 2026</p>
      </div>
      <div class="top-actions">
        ${tabs.map(([id, label]) => `
          <button class="btn ${state.projectTab === id ? "primary" : ""}" data-project-tab="${id}">${label}</button>
        `).join("")}
        <button class="btn" data-route-jump="tasks">Task list</button>
      </div>
    </div>
    <section class="panel">
      <div class="panel-head">
        <h2>${state.projectTab === "overview" ? "Project overview" : "Project costing"}</h2>
        <span class="badge ok">Live island</span>
      </div>
      <div class="panel-body">
        <div id="island-root" class="island-frame"></div>
      </div>
    </section>
  `;
}

async function mountIsland() {
  const root = document.querySelector("#island-root");
  if (!root || !state.assets) return;
  const doc = {
    name: "PROJ-0001",
    project_name: "Harbour warehouse fit-out",
    customer: "Northwind Traders",
    expected_start_date: "2026-11-01",
    expected_end_date: "2026-12-19",
    status: "Open",
    modified: "2026-12-02 09:00:00",
  };
  const key = state.projectTab === "overview" ? "erpnext.project_overview" : "erpnext.project_costing";
  const css = state.assets[`${key}.island.css`];
  const mod = await import(state.assets[`${key}.island.js`]);
  await mod.mount(root, {
    props: { name: doc.name, doctype: "Project", doc },
    styles: css ? [css] : [],
    host: {
      locale: state.settings.locale,
      user: "Administrator",
      base_url: "",
      navigate: (route) => toast(`Would open ${route}`),
      format: (value, df = {}, doc = {}) => {
        if (df.fieldtype === "Currency") {
          const currency = doc.currency || "USD";
          return new Intl.NumberFormat(state.settings.locale, {
            style: "currency",
            currency,
            maximumFractionDigits: Number(df.precision ?? 0),
          }).format(Number(value) || 0);
        }
        if (df.fieldtype === "Date") {
          return window.moment(value).format("D MMM YYYY");
        }
        return String(value ?? "");
      },
      format_axis_number: (value, df = {}, doc = {}) => {
        const currency = doc.currency || "USD";
        return new Intl.NumberFormat(state.settings.locale, {
          style: "currency",
          currency,
          notation: "compact",
          maximumFractionDigits: 1,
        }).format(Number(value) || 0);
      },
    },
  });
}

function bindViewHandlers() {
  document.querySelectorAll("[data-route-jump]").forEach((button) => {
    button.addEventListener("click", () => navigate(button.dataset.routeJump));
  });
  document.querySelectorAll("[data-project-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.projectTab = button.dataset.projectTab;
      render();
    });
  });
  document.querySelectorAll("[data-action]").forEach((button) => {
    button.addEventListener("click", () => toast(`${button.dataset.action} is ready in this workspace`));
  });
  const form = document.querySelector("#settings-form");
  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const data = new FormData(form);
      state.settings.company = String(data.get("company") || "").trim();
      state.settings.tagline = String(data.get("tagline") || "").trim();
      state.settings.locale = String(data.get("locale") || "en-US");
      saveSettings();
    });
    form.querySelectorAll("[data-accent]").forEach((button) => {
      button.addEventListener("click", () => {
        state.settings.accent = button.dataset.accent;
        form.querySelectorAll(".swatch").forEach((node) => node.classList.toggle("active", node === button));
        applyTheme();
      });
    });
    document.querySelector("#reset-settings")?.addEventListener("click", () => {
      localStorage.removeItem(STORAGE_KEY);
      state.settings = loadSettings();
      applyTheme();
      toast("Customisation reset");
      render();
    });
  }
}

async function render() {
  applyTheme();
  let content = "";
  if (state.route === "home") content = homeView();
  else if (state.route === "settings") content = settingsView();
  else if (state.route === "projects") content = projectsView();
  else content = modulePanel(state.route);

  renderShell(content);
  bindViewHandlers();
  if (state.route === "projects") await mountIsland();
  document.body.dataset.ready = "1";
  document.body.dataset.route = state.route;
}

async function boot() {
  const hash = location.hash.replace(/^#/, "");
  if (hash) state.route = hash;
  applyTheme();
  const [assets, modules] = await Promise.all([
    fetchJson("/assets/assets.json"),
    fetchJson("/fixtures/modules.json"),
  ]);
  state.assets = assets;
  state.modules = modules;
  await render();
}

boot().catch((error) => {
  document.querySelector("#app").innerHTML = `<main class="main"><div class="card"><h1>Workspace failed to load</h1><p>${escapeHtml(error.message)}</p></div></main>`;
});
