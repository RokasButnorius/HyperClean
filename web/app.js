/* ============================================================
   HyperClean — front-end logic
   ============================================================ */
(() => {
  "use strict";

  /* ---------------------------------------------------------- icons */
  const PATHS = {
    sparkle:
      '<path d="M12 3.2 13.9 9l5.8 1.9-5.8 1.9L12 18.6l-1.9-5.8L4.3 10.9 10.1 9 12 3.2Z"/><path d="M18.8 15.4l.8 2.3 2.3.8-2.3.8-.8 2.3-.8-2.3-2.3-.8 2.3-.8.8-2.3Z"/>',
    home:
      '<path d="M4 10.7 12 4l8 6.7V20a1 1 0 0 1-1 1h-4.6v-6.2H9.6V21H5a1 1 0 0 1-1-1V10.7Z"/>',
    chip:
      '<rect x="3.2" y="7.4" width="17.6" height="9.2" rx="2.2"/><path d="M7.5 16.6v2.2M11.3 16.6v2.2M15.1 16.6v2.2M18.9 16.6v2.2"/><path d="M7.2 10.4v3M10.4 10.4v3M13.6 10.4v3M16.8 10.4v3"/>',
    grid:
      '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    broom:
      '<path d="m9.06 11.9 8.07-8.06a2.85 2.85 0 1 1 4.03 4.03l-8.06 8.08"/><path d="M7.07 14.94c-1.66 0-3 1.35-3 3.02 0 1.33-2.5 1.52-2 2.02 1.08 1.1 2.49 2.02 4 2.02 2.2 0 4-1.8 4-4.04a3.01 3.01 0 0 0-3-3.02z"/>',
    chevron: '<path d="m9 6 6 6-6 6"/>',
    moon: '<path d="M20.5 14.4A8.6 8.6 0 0 1 9.6 3.5a8.6 8.6 0 1 0 10.9 10.9Z"/>',
    sun:
      '<circle cx="12" cy="12" r="4"/><path d="M12 2.6v2M12 19.4v2M4.6 12h-2M21.4 12h-2M5.8 5.8l1.4 1.4M16.8 16.8l1.4 1.4M18.2 5.8l-1.4 1.4M7.2 16.8l-1.4 1.4"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m16.6 16.6 4 4"/>',
    folder:
      '<path d="M3.5 7.5a2 2 0 0 1 2-2h3.6l2 2h7.4a2 2 0 0 1 2 2v8.2a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2V7.5Z"/>',
    trash:
      '<path d="M4 7h16"/><path d="M9.5 7V5.4c0-.8.6-1.4 1.4-1.4h2.2c.8 0 1.4.6 1.4 1.4V7"/><path d="M6.4 7 7.3 19a1.6 1.6 0 0 0 1.6 1.5h6.2a1.6 1.6 0 0 0 1.6-1.5L17.6 7"/><path d="M10 11v5.5M14 11v5.5"/>',
    shield:
      '<path d="M12 3.2 19 6v5.6c0 4.4-3 7.4-7 9.2-4-1.8-7-4.8-7-9.2V6l7-2.8Z"/><path d="m9.2 12 2 2 3.6-4"/>',
    refresh: '<path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><path d="M20.5 4.2v5.2h-5.2"/>',
    check: '<path d="m5 12.5 4.5 4.5L19.5 7"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    bolt: '<path d="M13.2 2.5 4.8 13.4h5.5l-.9 8.1 8.5-11h-5.4l.7-8Z"/>',
    browser:
      '<circle cx="12" cy="12" r="8.6"/><path d="M3.4 12h17.2"/><path d="M12 3.4c2.4 2.3 3.6 5.2 3.6 8.6s-1.2 6.3-3.6 8.6c-2.4-2.3-3.6-5.2-3.6-8.6S9.6 5.7 12 3.4Z"/>',
    gpu:
      '<rect x="3.2" y="7.4" width="17.6" height="9.2" rx="2.2"/><path d="M7.5 16.6v2.2M11.3 16.6v2.2M15.1 16.6v2.2M18.9 16.6v2.2"/><path d="M7.2 10.4v3M10.4 10.4v3M13.6 10.4v3M16.8 10.4v3"/>',
    bug:
      '<rect x="7" y="8" width="10" height="11" rx="5"/><path d="M12 8V5.5M9 5.5l1.2 2M15 5.5l-1.2 2M7 11H3.8M7 15.5H4M17 11h3.2M17 15.5h3M8.5 19l-1.6 2M15.5 19l1.6 2"/>',
    image:
      '<rect x="3.4" y="4.6" width="17.2" height="14.8" rx="3"/><circle cx="8.8" cy="9.6" r="1.6"/><path d="m4.5 17 4.8-4.4 4.2 3.8 2.6-2.4 3.6 3.2"/>',
    recycle:
      '<path d="M7 7.5a7 7 0 0 1 11.8 2.2"/><path d="M19.6 5.5v4.4h-4.4"/><path d="M17 16.5a7 7 0 0 1-11.8-2.2"/><path d="M4.4 18.5v-4.4h4.4"/>',
    update: '<path d="M12 3.5v11"/><path d="m7.5 10.5 4.5 4.5 4.5-4.5"/><path d="M4.5 19.5h15"/>',
    warning: '<path d="M12 3.8 21 19.6H3L12 3.8Z"/><path d="M12 9.2v5"/><circle cx="12" cy="17.2" r=".7" fill="currentColor" stroke="none"/>',
    pc: '<rect x="3.2" y="4.5" width="17.6" height="12" rx="2.6"/><path d="M9 20h6M12 16.5V20"/>',
    clock: '<circle cx="12" cy="12" r="8.6"/><path d="M12 7.5V12l3.2 2"/>',
    video: '<rect x="3.2" y="5.4" width="17.6" height="13.2" rx="2.6"/><path d="m10.2 9.4 4.6 2.6-4.6 2.6V9.4Z"/>',
    audio: '<path d="M9 17.5V6.6l9-1.9v10.6"/><circle cx="6.6" cy="17.6" r="2.4"/><circle cx="15.6" cy="15.3" r="2.4"/>',
    doc: '<path d="M6.5 3.4h7.1l4 4v13.2H6.5V3.4Z"/><path d="M13.6 3.4v4.1h4"/><path d="M9.2 12h6M9.2 15.5h6"/>',
    archive: '<rect x="3.6" y="4.6" width="16.8" height="15" rx="2.4"/><path d="M3.6 8.6h16.8"/><path d="M12 8.6v3M12 14.6v3"/>',
    code: '<path d="m9 8.4-3.8 3.6L9 15.6M15 8.4l3.8 3.6L15 15.6"/>',
    file: '<path d="M6.5 3.4h7.1l4 4v13.2H6.5V3.4Z"/><path d="M13.6 3.4v4.1h4"/>',
    map: '<path d="M9 4 3.6 6v14L9 18l6 2 5.4-2V4L15 6 9 4Z"/><path d="M9 4v14M15 6v14"/>',
    power: '<path d="M12 3.5v8"/><path d="M6.6 6.6a8 8 0 1 0 10.8 0"/>',
  };

  const icon = (name) =>
    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[name] || PATHS.sparkle}</svg>`;

  /* ---------------------------------------------------------- utils */
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const esc = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  const GB = 1024 ** 3;
  const MB = 1024 ** 2;

  function fmtGB(bytes) {
    return `${((bytes || 0) / GB).toFixed(1)} GB`;
  }

  function fmtBytes(bytes) {
    const n = Math.max(0, Number(bytes) || 0);
    if (n < 1024) return `${n} B`;
    if (n < MB) return `${(n / 1024).toFixed(0)} KB`;
    if (n < GB) return `${(n / MB).toFixed(n < 10 * MB ? 1 : 0)} MB`;
    return `${(n / GB).toFixed(n < 10 * GB ? 2 : 1)} GB`;
  }

  function relShort(days) {
    if (days === null || days === undefined) return "Never used";
    if (days <= 0) return "today";
    if (days === 1) return "yesterday";
    if (days < 30) return `${days} days ago`;
    if (days < 365) {
      const months = Math.round(days / 30);
      return `${months} ${months === 1 ? "month" : "months"} ago`;
    }
    const years = days / 365;
    return `${years < 10 ? years.toFixed(1) : Math.round(years)} years ago`;
  }

  function uptimeText(seconds) {
    const s = Math.max(0, Math.floor(seconds || 0));
    const d = Math.floor(s / 86400);
    const h = Math.floor((s % 86400) / 3600);
    const m = Math.floor((s % 3600) / 60);
    if (d > 0) return `${d}d ${h}h`;
    if (h > 0) return `${h}h ${m}m`;
    return `${m}m`;
  }

  function titleCase(text) {
    return String(text || "")
      .trim()
      .split(/\s+/)
      .map((w) => (w ? w[0].toUpperCase() + w.slice(1) : w))
      .join(" ");
  }

  const PALETTES = [
    ["#5b7cfa", "#8b5cf6"],
    ["#ff8a5b", "#f0436b"],
    ["#22c1a5", "#0e9f8a"],
    ["#f6b73c", "#f0642c"],
    ["#6a8dff", "#35c2f0"],
    ["#c46bff", "#7a5cff"],
    ["#ff6fa5", "#ff9a5a"],
    ["#4ade80", "#12b981"],
    ["#7c8cf8", "#b06df8"],
    ["#22b8cf", "#3b82f6"],
    ["#f78fb3", "#b06ab3"],
    ["#43cea2", "#185a9d"],
  ];

  function paletteFor(text) {
    let hash = 0;
    for (let i = 0; i < String(text).length; i++) hash = (hash * 31 + String(text).charCodeAt(i)) >>> 0;
    return PALETTES[hash % PALETTES.length];
  }

  function initialOf(name) {
    const match = String(name || "?").match(/[a-z0-9]/i);
    return match ? match[0].toUpperCase() : "?";
  }

  function setRing(el, percent) {
    if (!el) return;
    const r = Number(el.getAttribute("r")) || 84;
    const c = 2 * Math.PI * r;
    const pct = Math.max(0, Math.min(100, Number(percent) || 0));
    el.style.strokeDasharray = `${c}`;
    el.style.strokeDashoffset = `${c * (1 - pct / 100)}`;
  }

  /* ---------------------------------------------------------- api */
  const api = async (path, { method = "GET", body } = {}) => {
    const headers = { "X-HyperClean": "1" };
    if (body !== undefined) headers["Content-Type"] = "application/json";
    const res = await fetch(path, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      cache: "no-store",
    });
    let data = null;
    try {
      data = await res.json();
    } catch {
      /* ignore */
    }
    if (!res.ok) throw new Error((data && data.error) || `Request failed (${res.status})`);
    return data;
  };

  /* ---------------------------------------------------------- state */
  const state = {
    tab: "overview",
    system: null,
    junk: null,
    junkSig: "",
    junkTouched: false,
    apps: null,
    files: null,
    procs: [],
    filter: "all",
    sort: "size",
    query: "",
    sel: new Set(),
    fileFilter: "all",
    fileSort: "size",
    fileQuery: "",
    fileSel: new Set(),
    filePoll: null,
    about: null,
    junkSel: new Set(),
    junkPoll: null,
    appsPoll: null,
    theme: localStorage.getItem("hc.theme") || "light",
    deep: localStorage.getItem("hc.deep") === "1",
    bannerDismissed: localStorage.getItem("hc.banner") === "1",
    busy: false,
    uninstalling: false,
    suggestActions: [],
  };

  const FILTERS = [
    { id: "all", label: "All", fn: () => true },
    { id: "never", label: "Never used", fn: (a) => a.group === "never" },
    { id: "unknown", label: "No activity", fn: (a) => a.group === "unknown" },
    { id: "stale", label: "6+ months", fn: (a) => a.group === "stale" },
    { id: "year", label: "1+ year", fn: (a) => a.group === "stale" && (a.days_unused || 0) >= 365 },
    { id: "recent", label: "Recently used", fn: (a) => a.group === "recent" },
  ];

  const FILE_FILTERS = [
    { id: "all", label: "All", fn: () => true },
    { id: "large", label: "Large files", fn: (f) => f.size >= 100 * MB },
    { id: "old", label: "Old files", fn: (f) => f.age_days >= 365 },
    { id: "downloads", label: "Downloads", fn: (f) => f.downloads },
    { id: "recent", label: "Recent", fn: (f) => f.age_days <= 30 },
  ];

  const FILE_ICON = {
    image: "image",
    video: "video",
    audio: "audio",
    doc: "doc",
    archive: "archive",
    code: "code",
    app: "grid",
    file: "file",
  };

  /* ---------------------------------------------------------- toast */
  function toast(message, kind = "ok") {
    const host = $("#toasts");
    if (!host) return;
    const el = document.createElement("div");
    el.className = `toast ${kind}`;
    el.innerHTML = `${icon(kind === "err" || kind === "warn" ? "warning" : "check")}<span>${esc(message)}</span>`;
    host.appendChild(el);
    setTimeout(() => {
      el.classList.add("leaving");
      setTimeout(() => el.remove(), 240);
    }, 3800);
  }

  /* ---------------------------------------------------------- theme */
  function applyTheme(theme, persist = true) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    if (persist) localStorage.setItem("hc.theme", theme);
    const btn = $("#themeBtn");
    if (btn) btn.innerHTML = icon(theme === "dark" ? "sun" : "moon");
  }

  /* ---------------------------------------------------------- modal */
  let modalButtons = [];

  function openModal({ title, html, buttons = [] }) {
    $("#modalTitle").textContent = title;
    $("#modalBody").innerHTML = html;
    const foot = $("#modalFoot");
    foot.innerHTML = "";
    modalButtons = buttons;
    buttons.forEach((b) => {
      const el = document.createElement("button");
      el.className = `btn sm ${b.kind === "danger" ? "btn-danger" : b.kind === "ghost" ? "btn-ghost" : b.kind === "soft" ? "btn-soft" : "btn-primary"}`;
      el.textContent = b.label;
      el.addEventListener("click", () => {
        if (b.keepOpen !== true) closeModal();
        if (typeof b.onClick === "function") b.onClick();
      });
      foot.appendChild(el);
    });
    $("#modal").hidden = false;
  }

  function closeModal() {
    $("#modal").hidden = true;
  }

  /* ---------------------------------------------------------- progress */
  function showProgress(title, text) {
    $("#progTitle").textContent = title;
    $("#progText").textContent = text;
    $("#progBar").style.width = "0%";
    $("#progCount").textContent = "";
    $("#progPct").textContent = "";
    $("#progLog").textContent = "";
    $("#progSpinner").classList.remove("done");
    $("#progHide").hidden = true;
    $("#progress").hidden = false;
  }

  function updateProgress({ pct, title, text, count, pctLabel, log, done }) {
    if (typeof pct === "number") $("#progBar").style.width = `${Math.max(0, Math.min(100, pct))}%`;
    if (title) $("#progTitle").textContent = title;
    if (text) $("#progText").textContent = text;
    if (count !== undefined) $("#progCount").textContent = count;
    if (pctLabel !== undefined) $("#progPct").textContent = pctLabel;
    if (log !== undefined) $("#progLog").textContent = log;
    if (done) $("#progSpinner").classList.add("done");
    if (done) $("#progHide").hidden = false;
  }

  function hideProgress() {
    $("#progress").hidden = true;
  }

  /* ---------------------------------------------------------- job polling */
  let jobTimer = null;
  function pollJob(id, onTick, onDone) {
    if (jobTimer) clearTimeout(jobTimer);
    const started = Date.now();
    const tick = async () => {
      try {
        const job = await api(`/api/job/${encodeURIComponent(id)}`);
        onTick(job);
        if (job.state === "running") {
          jobTimer = setTimeout(tick, 700);
        } else {
          onDone(job);
        }
      } catch (err) {
        if (Date.now() - started > 180000) {
          onDone({ state: "error", error: err.message });
        } else {
          jobTimer = setTimeout(tick, 1200);
        }
      }
    };
    tick();
  }

  /* ---------------------------------------------------------- system */
  async function loadSystem(silent = false) {
    try {
      const s = await api("/api/system");
      state.system = s;
      renderSystem(s);
    } catch (err) {
      if (!silent) toast("Could not reach the HyperClean service", "err");
    }
  }

  function greetingText(user) {
    const hour = new Date().getHours();
    const part = hour < 5 ? "Good night" : hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";
    return `${part}, ${titleCase(user)}`;
  }

  function renderSystem(s) {
    $("#greeting").textContent = greetingText(s.user);
    $("#deviceLine").textContent = `${s.host} · ${s.os}${s.edition ? " " + s.edition : ""}${s.release ? " " + s.release : ""} · ${fmtGB(s.ram.total)} RAM`;
    $("#verLabel").textContent = s.version;

    const adminChip = $("#adminChip");
    adminChip.hidden = false;
    adminChip.className = `chip ${s.admin ? "chip-green" : "chip-muted"}`;
    adminChip.innerHTML = `${s.admin ? icon("shield") : ""}${s.admin ? "Administrator" : "Standard user"}`;
    adminChip.style.gap = "5px";
    adminChip.querySelector("svg")?.style.setProperty("width", "13px");
    adminChip.querySelector("svg")?.style.setProperty("height", "13px");

    const banner = $("#adminBanner");
    banner.hidden = s.admin || state.bannerDismissed;

    $("#pcHost").textContent = s.host;
    $("#pcFoot").textContent = `${s.arch} · Build ${s.build} · Up ${uptimeText(s.uptime)}`;

    const m = s.ram;
    $("#heroFree").textContent = fmtGB(m.avail);
    $("#heroUsed").textContent = fmtGB(m.used);
    $("#heroTotal").textContent = fmtGB(m.total);
    $("#heroPct").textContent = `${Math.round(m.percent)}%`;
    setRing($("#heroRing"), m.percent);

    $("#ramPct").textContent = `${Math.round(m.percent)}%`;
    setRing($("#ramRing"), m.percent);
    $("#ramUsed").textContent = fmtGB(m.used);
    $("#ramFree").textContent = fmtGB(m.avail);
    $("#ramTotal").textContent = fmtGB(m.total);

    $("#tileRam").textContent = fmtGB(m.avail);
    $("#tileRamSub").textContent = `${Math.round(m.percent)}% in use`;

    const disk = s.disk;
    $("#diskText").textContent = `${fmtBytes(disk.free)} free of ${fmtBytes(disk.total)}`;
    const diskBar = $("#diskBar");
    diskBar.style.width = `${Math.max(2, disk.percent)}%`;
    diskBar.classList.toggle("warn", disk.percent >= 85 && disk.percent < 94);
    diskBar.classList.toggle("danger", disk.percent >= 94);
    $("#memText").textContent = `${fmtBytes(m.used)} of ${fmtBytes(m.total)}`;
    const memBar = $("#memBar");
    memBar.style.width = `${Math.max(2, m.percent)}%`;
    memBar.classList.toggle("warn", m.percent >= 85 && m.percent < 94);
    memBar.classList.toggle("danger", m.percent >= 94);

    renderSuggestions();
  }

  /* ---------------------------------------------------------- suggestions */
  function renderSuggestions() {
    const host = $("#suggestions");
    const s = state.system;
    const j = state.junk;
    const stats = state.apps && state.apps.stats;
    const rows = [];
    state.suggestActions = [];

    if (j && j.total > 150 * MB) {
      rows.push({
        icon: "broom",
        tint: "tint-purple",
        title: `Clear ${fmtBytes(j.total)} of junk`,
        sub: "Temporary files, caches and leftovers",
        label: "Review",
        action: () => go("cleanup"),
      });
    }
    if (stats && stats.never > 0) {
      rows.push({
        icon: "grid",
        tint: "tint-green",
        title: `${stats.never} apps never opened`,
        sub: `${fmtBytes(stats.size_never)} could be reclaimed`,
        label: "Review",
        action: () => {
          go("apps");
          setFilter("never");
        },
      });
    }
    if (s && s.ram.percent >= 72) {
      rows.push({
        icon: "chip",
        tint: "tint-blue",
        title: `Memory at ${Math.round(s.ram.percent)}%`,
        sub: `${fmtGB(s.ram.avail)} available`,
        label: "Boost",
        action: () => boostMemory(),
      });
    }
    if (!rows.length) {
      const scanning = !j || (j.running && !j.total);
      rows.push({
        icon: scanning ? "refresh" : "check",
        tint: scanning ? "tint-blue" : "tint-green",
        title: scanning ? "Scanning for leftovers…" : "Everything looks tidy",
        sub: scanning ? "Checking caches, temp files and the Recycle Bin" : s ? `${fmtGB(s.ram.avail)} memory free, no urgent junk` : "Your PC is in good shape",
        label: scanning ? "View" : "Rescan",
        action: () => {
          if (!scanning) rescanAll();
          go("cleanup");
        },
      });
    }

    host.innerHTML = rows
      .slice(0, 2)
      .map(
        (r, i) => `
      <div class="suggest">
        <span class="suggest-icon ${r.tint}">${icon(r.icon)}</span>
        <div class="suggest-text"><b>${esc(r.title)}</b><span>${esc(r.sub)}</span></div>
        <button class="btn btn-soft sm" data-suggest="${i}">${esc(r.label)}</button>
      </div>`
      )
      .join("");
    state.suggestActions = rows.slice(0, 2).map((r) => r.action);
  }

  /* ---------------------------------------------------------- RAM */
  async function loadProcs(silent = false) {
    try {
      const data = await api("/api/ram/processes");
      state.procs = data.items || [];
      renderProcs();
      if (data.mem) {
        state.system = state.system || {};
      }
    } catch (err) {
      if (!silent) toast("Could not read process memory", "err");
    }
  }

  function renderProcs() {
    const host = $("#procList");
    if (!host) return;
    const items = state.procs || [];
    if (!items.length) {
      host.innerHTML = `<div class="proc-row"><div class="proc-main muted small">No process data available.</div></div>`;
      return;
    }
    const max = Math.max(...items.map((p) => p.mem || 0), 1);
    host.innerHTML = items
      .slice(0, 10)
      .map((p) => {
        const [c1, c2] = paletteFor(p.name);
        const pct = Math.max(3, ((p.mem || 0) / max) * 100);
        return `<div class="proc-row">
          <span class="proc-icon" style="background:linear-gradient(135deg,${c1},${c2})">${esc(initialOf(p.name))}</span>
          <div class="proc-main">
            <div class="proc-name">${esc(p.display || p.name)}
              <span class="muted small">· ${p.procs} process${p.procs === 1 ? "" : "es"}</span>
            </div>
            <div class="proc-bar"><i style="width:${pct}%"></i></div>
          </div>
          <b class="proc-mem">${fmtBytes(p.mem)}</b>
        </div>`;
      })
      .join("");
  }

  async function boostMemory() {
    if (state.busy) return;
    state.busy = true;
    const buttons = [$("#boostBtn"), $("#ramBoostBtn")];
    const originals = buttons.map((b) => (b ? b.innerHTML : ""));
    buttons.forEach((b) => {
      if (!b) return;
      b.disabled = true;
      b.innerHTML = `${icon("refresh")}Boosting…`;
    });
    try {
      const res = await api("/api/ram/clean", { method: "POST", body: { deep: state.deep } });
      if (res.freed && res.freed > 4 * MB) {
        toast(`Freed ${fmtBytes(res.freed)} of memory`, "ok");
      } else {
        toast("Memory is already tidy", "ok");
      }
      if (state.deep && !res.deep) toast("Deep clean needs administrator rights", "warn");
      await loadSystem(true);
      await loadProcs(true);
    } catch (err) {
      toast(err.message || "Memory boost failed", "err");
    } finally {
      state.busy = false;
      buttons.forEach((b, i) => {
        if (!b) return;
        b.disabled = false;
        b.innerHTML = originals[i];
      });
    }
  }

  /* ---------------------------------------------------------- junk */
  async function loadJunk(force = false) {
    try {
      const data = await api(`/api/junk${force ? "?refresh=1" : ""}`);
      state.junk = data;
      renderJunk();
      renderJunkSummary();
      renderSuggestions();
      if (data.running) scheduleJunkPoll();
    } catch (err) {
      toast("Junk scan failed", "err");
    }
  }

  function scheduleJunkPoll() {
    if (state.junkPoll) return;
    state.junkPoll = setTimeout(async () => {
      state.junkPoll = null;
      try {
        const data = await api("/api/junk");
        const changed = !state.junk || state.junkSig !== signature(data);
        state.junk = data;
        if (changed) {
          renderJunk();
        } else {
          updateJunkSizes(data);
        }
        renderJunkSummary();
        renderSuggestions();
        if (data.running) scheduleJunkPoll();
        else if (!state.junkTouched) {
          state.junkTouched = true;
          autoselectSafe(data);
          renderJunk();
        }
      } catch (err) {
        /* try again shortly */
        setTimeout(() => {
          state.junkPoll = null;
          scheduleJunkPoll();
        }, 1500);
      }
    }, 800);
  }

  function signature(data) {
    return (data.items || []).map((i) => `${i.id}:${i.done ? 1 : 0}`).join("|");
  }

  const JUNK_ICON = {
    temp_user: "broom",
    temp_windows: "pc",
    browser_cache: "browser",
    shader_cache: "gpu",
    crash_reports: "bug",
    thumbnails: "image",
    recycle: "recycle",
    wu_cache: "update",
    prefetch: "bolt",
    winold: "pc",
  };

  function autoselectSafe(data) {
    const safe = (data.items || []).filter((i) => i.safety === "safe" && i.done && i.size > 0);
    state.junkSel = new Set(safe.map((i) => i.id));
  }

  function junkCard(item) {
    const [c1, c2] = paletteFor(item.id);
    const scanning = !item.done;
    const empty = item.done && (!item.size || item.size < 1024);
    const selected = state.junkSel.has(item.id);
    const iconName = JUNK_ICON[item.id] || "broom";
    const sizeHtml = scanning
      ? `<span class="sk w-60"></span>`
      : `<span class="${empty ? "zero" : ""}">${empty ? "Empty" : fmtBytes(item.size)}</span>`;
    return `<div class="junk-card${selected ? " selected" : ""}" data-id="${esc(item.id)}">
      <span class="junk-icon" style="background:linear-gradient(135deg,${c1}22,${c2}22);color:${c1}">${icon(iconName)}</span>
      <div class="junk-info">
        <div class="junk-title">${esc(item.title)}
          ${item.admin ? '<span class="chip chip-muted">Admin</span>' : ""}
          ${item.safety === "caution" ? '<span class="chip chip-warn">Advanced</span>' : ""}
        </div>
        <div class="junk-desc">${esc(item.desc)}</div>
      </div>
      <div class="junk-size">${sizeHtml}</div>
      <input type="checkbox" class="cbx" data-id="${esc(item.id)}" ${selected ? "checked" : ""} ${
        scanning || empty ? "disabled" : ""
      } aria-label="Select ${esc(item.title)}">
    </div>`;
  }

  function renderJunk() {
    const data = state.junk;
    if (!data) return;
    state.junkSig = signature(data);
    const items = data.items || [];
    const scanning = data.running;

    if (!state.junkTouched && !scanning && items.length) {
      state.junkTouched = true;
      autoselectSafe(data);
    }

    const safe = items.filter((i) => i.safety === "safe");
    const deep = items.filter((i) => i.safety !== "safe");
    $("#junkSafe").innerHTML = safe.map(junkCard).join("");
    $("#junkDeep").innerHTML = deep.map(junkCard).join("");

    renderJunkSummary();
    updateJunkBulk();
  }

  function updateJunkSizes(data) {
    const items = data.items || [];
    for (const item of items) {
      const card = document.querySelector(`.junk-card[data-id="${item.id}"]`);
      if (!card) continue;
      const cell = card.querySelector(".junk-size");
      const cb = card.querySelector(".cbx");
      if (!cell) continue;
      if (!item.done) continue;
      const empty = !item.size || item.size < 1024;
      cell.innerHTML = `<span class="${empty ? "zero" : ""}">${empty ? "Empty" : fmtBytes(item.size)}</span>`;
      if (cb) cb.disabled = empty;
      if (empty && state.junkSel.has(item.id)) {
        state.junkSel.delete(item.id);
        card.classList.remove("selected");
        if (cb) cb.checked = false;
      }
    }
    updateJunkBulk();
  }

  function renderJunkSummary() {
    const data = state.junk;
    if (!data) return;
    const items = data.items || [];
    const scanning = data.running;
    const doneCount = items.filter((i) => i.done && i.size > 0).length;
    if (scanning && !data.total) {
      $("#junkTotal").innerHTML = '<span class="sk" style="display:inline-block;width:180px;height:36px;border-radius:12px;margin:4px 0"></span>';
      $("#tileJunk").innerHTML = '<span class="sk" style="display:inline-block;width:74px;height:19px;border-radius:7px;margin:2px 0"></span>';
    } else {
      $("#junkTotal").textContent = fmtBytes(data.total);
      $("#tileJunk").textContent = fmtBytes(data.total);
    }
    $("#junkSub").textContent = scanning
      ? "Scanning your PC for leftovers…"
      : data.total > 0
        ? `Found in ${doneCount} ${doneCount === 1 ? "place" : "places"} · ready to clean`
        : "Your PC is already clean";
    $("#tileJunkSub").textContent = scanning ? "Scanning…" : `${doneCount} categories`;

    const selected = items.filter((i) => state.junkSel.has(i.id));
    const total = selected.reduce((sum, i) => sum + (i.size || 0), 0);
    $("#cleanCount").textContent = `${selected.length} ${selected.length === 1 ? "category" : "categories"}`;
    $("#cleanSize").textContent = "· " + fmtBytes(total);
    updateJunkBulk();
  }

  function updateJunkBulk() {
    const bar = $("#cleanBulk");
    if (!bar) return;
    bar.hidden = state.junkSel.size === 0;
    const selected = (state.junk && state.junk.items ? state.junk.items : []).filter((i) => state.junkSel.has(i.id));
    const total = selected.reduce((sum, i) => sum + (i.size || 0), 0);
    $("#cleanCount").textContent = `${selected.length} ${selected.length === 1 ? "category" : "categories"} selected`;
    $("#cleanSize").textContent = `· ${fmtBytes(total)} will be freed`;
    const none = !state.junkSel.size;
    $("#cleanBtn").disabled = none;
    $("#cleanRun").disabled = none;
  }

  function toggleJunk(id, on) {
    const item = (state.junk && state.junk.items || []).find((i) => i.id === id);
    if (!item || !item.done || !item.size) return;
    if (on) state.junkSel.add(id);
    else state.junkSel.delete(id);
    state.junkTouched = true;
    const card = document.querySelector(`.junk-card[data-id="${id}"]`);
    if (card) {
      card.classList.toggle("selected", on);
      const cb = card.querySelector(".cbx");
      if (cb) cb.checked = on;
    }
    updateJunkBulk();
  }

  function confirmClean(ids) {
    const selected = ids && ids.length ? ids : Array.from(state.junkSel);
    if (!selected.length) {
      toast("Select something to clean first", "warn");
      return;
    }
    const items = (state.junk && state.junk.items ? state.junk.items : []).filter((i) => selected.includes(i.id));
    const total = items.reduce((sum, i) => sum + (i.size || 0), 0);
    const caution = items.some((i) => i.safety === "caution");
    const adminNeeded = items.some((i) => i.admin) && !(state.system && state.system.admin);
    openModal({
      title: "Clean junk files?",
      html: `<p>This frees <strong>${fmtBytes(total)}</strong> across ${items.length} ${
        items.length === 1 ? "category" : "categories"
      }. Your personal files are never touched.</p>
        <div class="confirm-box">${items
          .map(
            (i) =>
              `<div class="line"><span>${esc(i.title)}</span><span>${i.size ? fmtBytes(i.size) : "Empty"}</span></div>`
          )
          .join("")}</div>
        ${
          caution
            ? `<div class="warn-box">Some selected items are advanced: update packages will need to be re-downloaded and the previous Windows version can no longer be restored.</div>`
            : ""
        }
        ${
          adminNeeded
            ? `<div class="warn-box">Administrator rights are needed for some items. They will be skipped unless you restart as admin.</div>`
            : ""
        }`,
      buttons: [
        { label: "Cancel", kind: "ghost" },
        { label: `Clean ${fmtBytes(total)}`, kind: "primary", onClick: () => runClean(items.map((i) => i.id)) },
      ],
    });
  }

  async function runClean(ids) {
    if (!ids.length) return;
    try {
      const res = await api("/api/junk/clean", { method: "POST", body: { ids } });
      if (res.error) {
        toast(res.error, "warn");
        return;
      }
      showProgress("Cleaning junk files", "Removing the items you selected…");
      pollJob(
        res.job,
        (job) => {
          const pct = job.total ? (job.done / job.total) * 100 : 0;
          updateProgress({
            pct,
            text: job.current ? `Cleaning ${job.current}…` : "Preparing…",
            count: `${job.done} of ${job.total}`,
            pctLabel: `${Math.round(pct)}%`,
          });
        },
        (job) => {
          const freed = (job.result && job.result.freed) || 0;
          const skipped = (job.result && job.result.skipped) || 0;
          updateProgress({
            pct: 100,
            title: "Cleanup complete",
            text: `Freed ${fmtBytes(freed)} of disk space.`,
            count: skipped ? `${skipped} files were in use` : "",
            pctLabel: "100%",
            log: skipped ? `${skipped} file${skipped === 1 ? "" : "s"} were in use and were left alone.` : "",
            done: true,
          });
          toast(`Freed ${fmtBytes(freed)}`, "ok");
          state.junkTouched = true;
          state.junkSel.clear();
          loadJunk(true);
          loadSystem(true);
        }
      );
    } catch (err) {
      toast(err.message || "Cleanup failed", "err");
    }
  }

  /* ---------------------------------------------------------- apps */
  async function loadApps(force = false) {
    try {
      const data = await api(`/api/apps${force ? "?refresh=1" : ""}`);
      state.apps = data;
      if (data.status === "scanning") {
        renderAppsSkeleton();
        scheduleAppsPoll();
      } else if (data.status === "error") {
        $("#appsSub").textContent = "Could not read installed apps";
        $(".filter-row").style.display = "";
        $(".list-tools").style.display = "";
        $("#appList").innerHTML = "";
        $("#appsEmpty").hidden = false;
        toast(data.error || "App scan failed", "err");
      } else {
        renderApps();
        renderFilterRow();
      }
      renderAppsSummary();
      renderSuggestions();
    } catch (err) {
      toast("App scan failed", "err");
    }
  }

  function scheduleAppsPoll() {
    if (state.appsPoll) return;
    state.appsPoll = setTimeout(async () => {
      state.appsPoll = null;
      await loadApps();
    }, 650);
  }

  function renderAppsSkeleton() {
    $("#appsSub").textContent = "Checking when your apps were last used…";
    $(".filter-row").style.display = "none";
    $(".list-tools").style.display = "none";
    const rows = Array.from({ length: 6 })
      .map(() => '<div class="skeleton-row" style="height:60px"></div>')
      .join("");
    $("#appList").innerHTML = rows;
    $("#appsEmpty").hidden = true;
    $("#appsBulk").hidden = true;
  }

  function renderAppsSummary() {
    const data = state.apps;
    if (!data) return;
    if (data.status !== "ready") return;
    const stats = data.stats || {};
    const unused = (stats.never || 0) + (stats.unknown || 0) + (stats.stale || 0);
    $("#appsSub").textContent = `${stats.all || 0} installed · ${unused} with no recent use · ${fmtBytes(
      stats.size_unused || 0
    )} reclaimable`;
    $("#tileApps").textContent = `${stats.never || 0}`;
    $("#tileAppsSub").textContent = `${fmtBytes(stats.size_never || 0)} reclaimable`;
    const badge = $("#appsBadge");
    if (stats.never > 0) {
      badge.hidden = false;
      badge.textContent = String(stats.never);
    } else {
      badge.hidden = true;
    }
  }

  function filterLabel(f, items) {
    let count = 0;
    for (const a of items) if (f.fn(a)) count++;
    return `<button class="filter${state.filter === f.id ? " active" : ""}" data-filter="${f.id}">${f.label}<i>${count}</i></button>`;
  }

  function renderFilterRow() {
    const items = (state.apps && state.apps.items) || [];
    $("#filterRow").innerHTML = FILTERS.map((f) => filterLabel(f, items)).join("");
  }

  function visibleApps() {
    let list = (state.apps && state.apps.items) || [];
    const f = FILTERS.find((x) => x.id === state.filter) || FILTERS[0];
    list = list.filter(f.fn);
    const q = state.query.trim().toLowerCase();
    if (q) list = list.filter((a) => `${a.name} ${a.publisher || ""}`.toLowerCase().includes(q));
    const sorted = list.slice();
    if (state.sort === "name") sorted.sort((a, b) => a.name.localeCompare(b.name));
    else if (state.sort === "oldest")
      sorted.sort((a, b) => (b.days_unused ?? 99999) - (a.days_unused ?? 99999));
    else sorted.sort((a, b) => (b.size || 0) - (a.size || 0));
    return sorted;
  }

  function usagePill(a) {
    if (a.group === "protected") return '<span class="mini-pill sys"><i></i>System app</span>';
    if (a.running) return '<span class="mini-pill ok"><i></i>Running now</span>';
    if (a.group === "never") return '<span class="mini-pill never"><i></i>Never used</span>';
    if (a.group === "unknown") return '<span class="mini-pill warn"><i></i>No recent activity</span>';
    if (a.group === "recent") return `<span class="mini-pill ok"><i></i>Used ${relShort(a.days_unused)}</span>`;
    return `<span class="mini-pill warn"><i></i>${relShort(a.days_unused)}</span>`;
  }

  function appRow(a, index, fresh) {
    const [c1, c2] = paletteFor(a.name);
    const selected = state.sel.has(a.id);
    const meta = [a.publisher || "Unknown publisher", a.version ? `v${a.version}` : null]
      .filter(Boolean)
      .join(" · ");
    return `<div class="app-row${selected ? " selected" : ""}" data-id="${esc(a.id)}" ${
      fresh ? `style="animation-delay:${Math.min(index * 16, 220)}ms"` : 'style="animation:none"'
    }>
      <span class="app-tile" style="--c1:${c1};--c2:${c2}">${esc(initialOf(a.name))}</span>
      <div class="app-info">
        <div class="app-name"><span>${esc(a.name)}</span>${
          a.group === "protected" ? '<span class="chip chip-muted">System</span>' : ""
        }</div>
        <div class="app-meta">${esc(meta)}</div>
      </div>
      <div class="app-usage">
        ${usagePill(a)}
        <span class="app-size">${a.size ? fmtBytes(a.size) : "Size unknown"}</span>
      </div>
      <div class="app-actions">
        <button class="icon-btn tiny" data-act="folder" title="Open install folder">${icon("folder")}</button>
        ${
          a.protected
            ? ""
            : `<button class="icon-btn tiny danger" data-act="uninstall" title="Uninstall ${esc(a.name)}">${icon("trash")}</button>`
        }
        <input type="checkbox" class="cbx" data-id="${esc(a.id)}" ${selected ? "checked" : ""} ${
          a.protected ? "disabled" : ""
        } aria-label="Select ${esc(a.name)}">
      </div>
    </div>`;
  }

  function renderApps(fresh = true) {
    const list = visibleApps();
    $(".filter-row").style.display = "";
    $(".list-tools").style.display = "";
    $("#appList").innerHTML = list.map((a, i) => appRow(a, i, fresh)).join("");
    $("#appsEmpty").hidden = list.length > 0;
    updateSelectAll();
    updateAppsBulk();
  }

  function updateSelectAll() {
    const visible = visibleApps().filter((a) => !a.protected);
    const selected = visible.filter((a) => state.sel.has(a.id)).length;
    const box = $("#selectAll");
    box.checked = visible.length > 0 && selected === visible.length;
    box.indeterminate = selected > 0 && selected < visible.length;
  }

  function updateAppsBulk() {
    const bar = $("#appsBulk");
    if (!bar) return;
    if (!state.sel.size) {
      bar.hidden = true;
      return;
    }
    bar.hidden = false;
    const items = new Map(((state.apps && state.apps.items) || []).map((a) => [a.id, a]));
    let size = 0;
    for (const id of state.sel) size += (items.get(id) && items.get(id).size) || 0;
    $("#bulkCount").textContent = `${state.sel.size} app${state.sel.size === 1 ? "" : "s"} selected`;
    $("#bulkSize").textContent = size ? `${fmtBytes(size)} will be freed` : "Pick apps to remove";
    updateSelectAll();
  }

  function setSelected(id, on) {
    const app = ((state.apps && state.apps.items) || []).find((a) => a.id === id);
    if (!app || app.protected) return;
    if (on) state.sel.add(id);
    else state.sel.delete(id);
    const row = document.querySelector(`.app-row[data-id="${id}"]`);
    if (row) {
      row.classList.toggle("selected", on);
      const cb = row.querySelector(".cbx");
      if (cb) cb.checked = on;
    }
    updateAppsBulk();
  }

  function setFilter(id) {
    state.filter = id;
    $$("#filterRow .filter").forEach((el) => el.classList.toggle("active", el.dataset.filter === id));
    renderApps(false);
  }

  function setQuery(q) {
    state.query = q;
    renderApps(false);
  }

  function uninstallOne(id) {
    const app = ((state.apps && state.apps.items) || []).find((a) => a.id === id);
    if (!app) return;
    if (app.protected) {
      toast("System components are protected", "warn");
      return;
    }
    openModal({
      title: `Uninstall ${app.name}?`,
      html: `<p><strong>${esc(app.name)}</strong>${app.publisher ? ` by ${esc(app.publisher)}` : ""} will be removed${
        app.size ? `, freeing about <strong>${fmtBytes(app.size)}</strong>` : ""
      }.</p>
        <div class="confirm-box">
          <div class="line"><span>Last used</span><span>${esc(relShort(app.days_unused))}</span></div>
          <div class="line"><span>Installed</span><span>${esc(app.version || "Unknown version")}</span></div>
          <div class="line"><span>Reclaimable</span><span>${app.size ? fmtBytes(app.size) : "Unknown"}</span></div>
        </div>
        <div class="warn-box">Most apps uninstall quietly. If the app's own uninstaller opens, finish it there — it may ask questions.</div>`,
      buttons: [
        { label: "Cancel", kind: "ghost" },
        {
          label: "Uninstall",
          kind: "danger",
          onClick: () => startUninstall([id], "auto"),
        },
      ],
    });
  }

  function uninstallSelected() {
    const ids = Array.from(state.sel);
    if (!ids.length) return;
    const items = ((state.apps && state.apps.items) || []).filter((a) => state.sel.has(a.id) && !a.protected);
    if (!items.length) {
      toast("Nothing removable is selected", "warn");
      return;
    }
    const total = items.reduce((sum, a) => sum + (a.size || 0), 0);
    openModal({
      title: `Uninstall ${items.length} app${items.length === 1 ? "" : "s"}?`,
      html: `<p>This frees about <strong>${fmtBytes(total)}</strong>. Uninstalling cannot be undone without reinstalling.</p>
        <div class="confirm-box">${items
          .map((a) => `<div class="line"><span>${esc(a.name)}</span><span>${a.size ? fmtBytes(a.size) : "—"}</span></div>`)
          .join("")}</div>
        <div class="warn-box">Uninstallers will run one after another. Some may open their own window and ask questions. For a fully silent run, restart HyperClean as administrator.</div>`,
      buttons: [
        { label: "Cancel", kind: "ghost" },
        {
          label: `Uninstall ${items.length}`,
          kind: "danger",
          onClick: () => startUninstall(items.map((a) => a.id), "auto"),
        },
      ],
    });
  }

  function failureSummary(removed, manual, failed) {
    const bits = [];
    if (removed) bits.push(`${removed} removed`);
    if (manual) bits.push(`${manual} needing a click`);
    if (failed) bits.push(`${failed} failed`);
    return bits.join(" · ") || "No uninstallers ran";
  }

  async function startUninstall(ids, mode) {
    if (state.uninstalling) {
      toast("An uninstall is already running", "warn");
      return;
    }
    state.uninstalling = true;
    try {
      const res = await api("/api/apps/uninstall", { method: "POST", body: { ids, mode } });
      if (res.error) {
        toast(res.error, "warn");
        state.uninstalling = false;
        return;
      }
      showProgress("Uninstalling apps", "Windows is removing the selected apps…");
      pollJob(
        res.job,
        (job) => {
          const pct = job.total ? (job.done / job.total) * 100 : 0;
          const lastLog = (job.log || []).slice(-3).join("\n");
          updateProgress({
            pct,
            text: job.current ? `Removing ${job.current}…` : "Preparing…",
            count: `${job.done} of ${job.total}`,
            pctLabel: `${Math.round(pct)}%`,
            log: lastLog,
          });
        },
        (job) => {
          const removed = (job.removed || []).length;
          const manual = job.manual || [];
          const failed = job.failed || [];
          const lines = [];
          if (removed) lines.push(`${removed} removed cleanly.`);
          if (manual.length)
            lines.push(...manual.slice(0, 6).map((n) => `↻ ${n}: finish in its uninstall window.`));
          if (failed.length) lines.push(...failed.slice(0, 6).map((f) => `✗ ${f.name}: ${f.reason}`));
          if (job.error) lines.push(job.error);
          const bits = [];
          if (removed) bits.push(`${removed} removed`);
          if (manual.length) bits.push(`${manual.length} installer${manual.length === 1 ? "" : "s"} opened`);
          if (failed.length) bits.push(`${failed.length} failed`);
          updateProgress({
            pct: 100,
            title: "Uninstall finished",
            text: bits.length ? bits.join(" · ") : "Nothing was removed",
            count: "",
            pctLabel: "100%",
            log: lines.join("\n"),
            done: true,
          });
          toast(
            failureSummary(removed, manual.length, failed.length),
            failed.length ? "warn" : "ok"
          );
          state.sel.clear();
          state.uninstalling = false;
          loadApps(true);
          setTimeout(() => loadSystem(true), 800);
        }
      );
    } catch (err) {
      state.uninstalling = false;
      toast(err.message || "Uninstall failed", "err");
    }
  }

  async function openFolder(id) {
    try {
      const res = await api("/api/apps/open", { method: "POST", body: { id } });
      if (!res.ok) toast("Install folder not found", "warn");
    } catch (err) {
      toast("Could not open the folder", "err");
    }
  }

  function selectUnused() {
    const items = (state.apps && state.apps.items) || [];
    const unused = items.filter((a) => !a.protected && ["never", "stale"].includes(a.group));
    if (!unused.length) {
      toast("No unused apps found", "ok");
      return;
    }
    unused.forEach((a) => state.sel.add(a.id));
    renderApps(false);
    toast(`${unused.length} unused app${unused.length === 1 ? "" : "s"} selected`, "ok");
  }

  /* ---------------------------------------------------------- files */
  async function loadFiles(force = false) {
    try {
      const data = await api(`/api/files${force ? "?refresh=1" : ""}`);
      state.files = data;
      renderFilesSummary();
      if (data.status === "scanning") {
        renderFilesSkeleton();
        scheduleFilesPoll();
      } else {
        renderFileFilters();
        renderFiles();
      }
    } catch (err) {
      toast("File scan failed", "err");
    }
  }

  function scheduleFilesPoll() {
    if (state.filePoll) return;
    state.filePoll = setTimeout(async () => {
      state.filePoll = null;
      try {
        const data = await api("/api/files");
        state.files = data;
        renderFilesSummary();
        if (data.status === "scanning") {
          renderFilesSkeleton();
          scheduleFilesPoll();
        } else {
          renderFileFilters();
          renderFiles();
        }
      } catch (err) {
        setTimeout(() => {
          state.filePoll = null;
          scheduleFilesPoll();
        }, 1500);
      }
    }, 800);
  }

  function shortDir(path) {
    const parts = String(path || "").split(/[\\/]/).filter(Boolean);
    return parts.length ? parts[parts.length - 1] : "your files";
  }

  function filesPage() {
    return document.querySelector('[data-page="files"]');
  }

  function renderFilesSummary() {
    const d = state.files;
    if (!d) return;
    const page = filesPage();
    const strip = $("#fileScanStrip");
    const sub = $("#filesSub");

    if (d.status === "scanning") {
      const seen = Number(d.seen || 0).toLocaleString();
      sub.textContent = d.current
        ? `Scanning ${shortDir(d.current)}… ${seen} files checked${d.found ? ` · ${d.found} found` : ""}`
        : "Scanning your personal folders…";
      strip.hidden = false;
      $("#tileFiles").innerHTML =
        '<span class="sk" style="display:inline-block;width:70px;height:19px;border-radius:7px;margin:2px 0"></span>';
      $("#tileFilesSub").textContent = "Scanning…";
      return;
    }

    strip.hidden = true;
    if (d.status === "ready") {
      const note = d.truncated ? " · showing first 2,500" : "";
      sub.textContent = `${d.found} large or old files · ${fmtBytes(d.total_size)}${note}`;
      $("#tileFiles").textContent = fmtBytes(d.total_size);
      $("#tileFilesSub").textContent = `${d.found} large or old files`;
    } else {
      sub.textContent = "Not scanned yet.";
      $("#tileFiles").textContent = "—";
      $("#tileFilesSub").textContent = "Open Files to scan";
    }
    if (page) page.querySelector(".filter-row").style.display = "";
  }

  function renderFilesSkeleton() {
    const page = filesPage();
    if (!page) return;
    page.querySelector(".filter-row").style.display = "none";
    page.querySelector(".list-tools").style.display = "none";
    const rows = Array.from({ length: 6 })
      .map(() => '<div class="skeleton-row" style="height:60px"></div>')
      .join("");
    $("#fileList").innerHTML = rows;
    $("#filesEmpty").hidden = true;
    $("#filesBulk").hidden = true;
  }

  function fileFilterCount(f) {
    let count = 0;
    for (const item of (state.files && state.files.items) || []) if (f.fn(item)) count++;
    return count;
  }

  function renderFileFilters() {
    const host = $("#fileFilters");
    if (!host) return;
    host.innerHTML = FILE_FILTERS.map(
      (f) =>
        `<button class="filter${state.fileFilter === f.id ? " active" : ""}" data-ffilter="${f.id}">${f.label}<i>${fileFilterCount(
          f
        )}</i></button>`
    ).join("");
  }

  function visibleFiles() {
    let list = (state.files && state.files.items) || [];
    const f = FILE_FILTERS.find((x) => x.id === state.fileFilter) || FILE_FILTERS[0];
    list = list.filter(f.fn);
    const q = state.fileQuery.trim().toLowerCase();
    if (q) list = list.filter((item) => `${item.name} ${item.dir}`.toLowerCase().includes(q));
    const sorted = list.slice();
    if (state.fileSort === "name") sorted.sort((a, b) => a.name.localeCompare(b.name));
    else if (state.fileSort === "oldest") sorted.sort((a, b) => b.age_days - a.age_days);
    else sorted.sort((a, b) => b.size - a.size);
    return sorted;
  }

  function fileRow(f, index, fresh) {
    const selected = state.fileSel.has(f.id);
    const sizeClass = f.size >= GB ? "never" : f.size >= 100 * MB ? "warn" : "sys";
    const ageText = f.age_days <= 0 ? "today" : relShort(f.age_days);
    const modified = new Date(f.mtime * 1000).toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
    const folder = String(f.dir || "").replace(/^([A-Za-z]:\\Users\\[^\\]+)/i, "~");
    return `<div class="app-row file-row${selected ? " selected" : ""}" data-id="${esc(f.id)}" ${
      fresh ? `style="animation-delay:${Math.min(index * 14, 220)}ms"` : 'style="animation:none"'
    }>
      <span class="app-tile kind-${esc(f.kind)}">${icon(FILE_ICON[f.kind] || "file")}</span>
      <div class="app-info">
        <div class="app-name"><span title="${esc(f.name)}">${esc(f.name)}</span>${
          f.downloads ? '<span class="chip chip-muted">Download</span>' : ""
        }</div>
        <div class="app-meta">${esc(folder)} · Modified ${modified}</div>
      </div>
      <div class="app-usage">
        <span class="mini-pill ${sizeClass}">${fmtBytes(f.size)}</span>
        <span class="app-size">${ageText}</span>
      </div>
      <div class="app-actions">
        <button class="icon-btn tiny" data-act="folder" title="Show in Explorer">${icon("folder")}</button>
        <button class="icon-btn tiny danger" data-act="delete" title="Move to Recycle Bin">${icon("trash")}</button>
        <input type="checkbox" class="cbx" data-id="${esc(f.id)}" ${selected ? "checked" : ""} aria-label="Select ${esc(
      f.name
    )}">
      </div>
    </div>`;
  }

  function renderFiles(fresh = true) {
    const page = filesPage();
    if (!page) return;
    page.querySelector(".filter-row").style.display = "";
    page.querySelector(".list-tools").style.display = "";
    const list = visibleFiles();
    $("#fileList").innerHTML = list.map((f, i) => fileRow(f, i, fresh)).join("");
    $("#filesEmpty").hidden = list.length > 0;
    $("#filesEmptyText").textContent =
      state.files && state.files.found > 0
        ? "No files match this filter."
        : "No large or old files were found in your personal folders.";
    updateFileSelectAll();
    updateFileBulk();
  }

  function updateFileSelectAll() {
    const visible = visibleFiles();
    const selected = visible.filter((f) => state.fileSel.has(f.id)).length;
    const box = $("#fileSelectAll");
    box.checked = visible.length > 0 && selected === visible.length;
    box.indeterminate = selected > 0 && selected < visible.length;
  }

  function updateFileBulk() {
    const bar = $("#filesBulk");
    if (!bar) return;
    if (!state.fileSel.size) {
      bar.hidden = true;
      return;
    }
    bar.hidden = false;
    const items = new Map(((state.files && state.files.items) || []).map((f) => [f.id, f]));
    let size = 0;
    for (const id of state.fileSel) size += (items.get(id) && items.get(id).size) || 0;
    $("#fileBulkCount").textContent = `${state.fileSel.size} file${state.fileSel.size === 1 ? "" : "s"} selected`;
    $("#fileBulkSize").textContent = `${fmtBytes(size)} will move to the Recycle Bin`;
    updateFileSelectAll();
  }

  function setFileSelected(id, on) {
    if (on) state.fileSel.add(id);
    else state.fileSel.delete(id);
    const row = document.querySelector(`.file-row[data-id="${id}"]`);
    if (row) {
      row.classList.toggle("selected", on);
      const cb = row.querySelector(".cbx");
      if (cb) cb.checked = on;
    }
    updateFileBulk();
  }

  function setFileFilter(id) {
    state.fileFilter = id;
    $$("#fileFilters .filter").forEach((el) => el.classList.toggle("active", el.dataset.ffilter === id));
    renderFiles(false);
  }

  function selectLargeFiles() {
    const items = (state.files && state.files.items) || [];
    const large = items.filter((f) => f.size >= 100 * MB);
    if (!large.length) {
      toast("No files over 100 MB found", "ok");
      return;
    }
    large.forEach((f) => state.fileSel.add(f.id));
    renderFiles(false);
    toast(`${large.length} large file${large.length === 1 ? "" : "s"} selected`, "ok");
  }

  function confirmFileDelete(ids) {
    const chosen = ids && ids.length ? ids : Array.from(state.fileSel);
    if (!chosen.length) {
      toast("Select a file first", "warn");
      return;
    }
    const items = ((state.files && state.files.items) || []).filter((f) => chosen.includes(f.id));
    const total = items.reduce((sum, f) => sum + f.size, 0);
    openModal({
      title: `Recycle ${items.length} file${items.length === 1 ? "" : "s"}?`,
      html: `<p>This moves <strong>${fmtBytes(total)}</strong> to the Recycle Bin. You can restore everything from there until it is emptied.</p>
        <div class="confirm-box">${items
          .slice(0, 12)
          .map(
            (f) =>
              `<div class="line"><span title="${esc(f.path)}">${esc(f.name)}</span><span>${fmtBytes(f.size)}</span></div>`
          )
          .join("")}${items.length > 12 ? `<div class="line"><span>and ${items.length - 12} more…</span><span></span></div>` : ""}</div>
        <div class="warn-box">Nothing is permanently deleted. Empty the Recycle Bin yourself when you are sure.</div>`,
      buttons: [
        { label: "Cancel", kind: "ghost" },
        { label: `Recycle ${fmtBytes(total)}`, kind: "danger", onClick: () => deleteFiles(chosen) },
      ],
    });
  }

  async function deleteFiles(ids) {
    try {
      const res = await api("/api/files/delete", { method: "POST", body: { ids } });
      if (res.error) {
        toast(res.error, "warn");
        return;
      }
      if (res.removed) {
        toast(
          `${res.removed} file${res.removed === 1 ? "" : "s"} moved to the Recycle Bin · ${fmtBytes(res.freed)}`,
          "ok"
        );
      }
      if (res.failed) toast(`${res.failed} file${res.failed === 1 ? "" : "s"} could not be moved`, "warn");
      const gone = new Set(ids);
      state.fileSel = new Set(Array.from(state.fileSel).filter((id) => !gone.has(id)));
      await loadFiles();
    } catch (err) {
      toast(err.message || "Could not delete the files", "err");
    }
  }

  async function openFileFolder(id) {
    try {
      const res = await api("/api/files/open", { method: "POST", body: { id } });
      if (!res.ok) toast("File is no longer there", "warn");
    } catch (err) {
      toast("Could not open Explorer", "err");
    }
  }

  /* ---------------------------------------------------------- about */
  async function showAbout(kind) {
    try {
      if (!state.about) state.about = await api("/api/about");
      const text = kind === "privacy" ? state.about.privacy : state.about.license;
      openModal({
        title: kind === "privacy" ? "Privacy policy" : "MIT License",
        html: `<p class="muted small" style="margin-bottom:10px">HyperClean ${esc(state.about.version)} · ${esc(
          state.about.copyright
        )}</p><div class="legal">${esc(text || "Document not available.")}</div>`,
        buttons: [{ label: "Close", kind: "soft" }],
      });
    } catch (err) {
      toast("Could not load the document", "err");
    }
  }

  /* ---------------------------------------------------------- elevation */
  async function elevate() {
    const btn = $("#elevateBtn");
    if (btn) {
      btn.disabled = true;
      btn.textContent = "Restarting…";
    }
    try {
      await api("/api/elevate", { method: "POST" });
    } catch {
      /* the server may exit before replying */
    }
    showProgress("Restarting as administrator", "Approve the Windows prompt, then HyperClean reconnects automatically.");
    updateProgress({ pct: 100, text: "Waiting for the elevated service…", log: "" });
    let tries = 0;
    const timer = setInterval(async () => {
      tries++;
      try {
        const s = await api("/api/system");
        if (s && s.admin) {
          clearInterval(timer);
          location.reload();
        }
      } catch {
        /* service is restarting */
      }
      if (tries > 45) {
        clearInterval(timer);
        hideProgress();
        toast("Could not restart as administrator", "err");
        if (btn) {
          btn.disabled = false;
          btn.textContent = "Restart as admin";
        }
      }
    }, 900);
  }

  /* ---------------------------------------------------------- navigation */
  function go(tab) {
    if (!tab) return;
    state.tab = tab;
    $$(".tab").forEach((el) => el.classList.toggle("active", el.dataset.tab === tab));
    $$(".page").forEach((el) => el.classList.toggle("active", el.dataset.page === tab));
    if (location.hash !== `#${tab}`) history.replaceState(null, "", `#${tab}`);
    if (tab === "ram") loadProcs(true);
    if (tab === "files") {
      if (!state.files || state.files.status === "idle") loadFiles();
      else if (state.files.status === "ready") {
        renderFilesSummary();
        renderFileFilters();
        renderFiles(false);
      }
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function rescanAll() {
    state.junkTouched = false;
    loadJunk(true);
    loadApps(true);
    loadSystem(true);
  }

  /* ---------------------------------------------------------- heartbeat */
  function heartbeat() {
    fetch("/api/heartbeat", { method: "POST", headers: { "X-HyperClean": "1" }, body: "{}" }).catch(() => {});
  }

  /* ---------------------------------------------------------- boot */
  function boot() {
    const params = new URLSearchParams(location.search);
    const themeParam = params.get("theme");
    applyTheme(themeParam === "dark" || themeParam === "light" ? themeParam : state.theme, false);
    $$("[data-icon]").forEach((el) => {
      el.innerHTML = icon(el.dataset.icon);
    });
    $("#appSearch").value = "";
    $("#deepToggle").checked = state.deep;
    if (!(state.system && state.system.admin)) {
      $("#deepHint").textContent = "Deep clean needs administrator rights — normal boost works without it.";
    }

    /* tabs */
    $$(".tab").forEach((el) =>
      el.addEventListener("click", () => {
        go(el.dataset.tab);
        if (el.dataset.tab === "apps") {
          renderFilterRow();
          renderApps(false);
        }
        if (el.dataset.tab === "files" && state.files && state.files.status === "ready") {
          renderFileFilters();
          renderFiles(false);
        }
        if (el.dataset.tab === "cleanup") renderJunk();
      })
    );
    $$("[data-goto]").forEach((el) => el.addEventListener("click", () => go(el.dataset.goto)));

    /* theme */
    $("#themeBtn").addEventListener("click", () =>
      applyTheme(state.theme === "dark" ? "light" : "dark")
    );

    /* admin banner */
    $("#dismissBanner").addEventListener("click", () => {
      state.bannerDismissed = true;
      localStorage.setItem("hc.banner", "1");
      $("#adminBanner").hidden = true;
    });
    $("#elevateBtn").addEventListener("click", elevate);

    /* boosts */
    $("#boostBtn").addEventListener("click", boostMemory);
    $("#ramBoostBtn").addEventListener("click", boostMemory);
    $("#fullCleanBtn").addEventListener("click", fullClean);

    /* deep switch */
    $("#deepToggle").addEventListener("change", (ev) => {
      state.deep = ev.target.checked;
      localStorage.setItem("hc.deep", state.deep ? "1" : "0");
      const admin = state.system && state.system.admin;
      $("#deepHint").textContent = state.deep
        ? admin
          ? "Standby memory will be purged as well. Windows reloads it as needed."
          : "Deep clean needs administrator rights — normal boost works without it."
        : "Trims background working sets. Apps stay open.";
    });

    /* suggestions */
    $("#suggestions").addEventListener("click", (ev) => {
      const btn = ev.target.closest("[data-suggest]");
      if (!btn) return;
      const idx = Number(btn.dataset.suggest);
      const action = state.suggestActions[idx];
      if (action) action();
    });

    /* junk cards */
    const junkClick = (ev) => {
      const card = ev.target.closest(".junk-card");
      if (!card) return;
      const cb = card.querySelector(".cbx");
      if (ev.target.closest(".cbx")) return;
      if (!cb || cb.disabled) return;
      cb.checked = !cb.checked;
      toggleJunk(card.dataset.id, cb.checked);
    };
    $("#junkSafe").addEventListener("click", junkClick);
    $("#junkDeep").addEventListener("click", junkClick);
    const junkChange = (ev) => {
      const cb = ev.target.closest(".cbx");
      if (!cb) return;
      toggleJunk(cb.dataset.id, cb.checked);
    };
    $("#junkSafe").addEventListener("change", junkChange);
    $("#junkDeep").addEventListener("change", junkChange);
    $("#cleanBtn").addEventListener("click", () => confirmClean());
    $("#cleanRun").addEventListener("click", () => confirmClean());
    $("#cleanClear").addEventListener("click", () => {
      state.junkSel.clear();
      state.junkTouched = true;
      renderJunk();
    });
    $("#rescanBtn").addEventListener("click", () => {
      state.junkTouched = false;
      state.junkSel.clear();
      loadJunk(true);
    });

    /* apps */
    $("#appSearch").addEventListener("input", (ev) => {      clearTimeout(state._searchTimer);
      state._searchTimer = setTimeout(() => setQuery(ev.target.value), 120);
    });
    $("#filterRow").addEventListener("click", (ev) => {
      const btn = ev.target.closest(".filter");
      if (!btn) return;
      setFilter(btn.dataset.filter);
    });
    $("#sortSel").addEventListener("change", (ev) => {
      state.sort = ev.target.value;
      renderApps(false);
    });
    $("#selectAll").addEventListener("change", (ev) => {
      const on = ev.target.checked;
      visibleApps()
        .filter((a) => !a.protected)
        .forEach((a) => (on ? state.sel.add(a.id) : state.sel.delete(a.id)));
      renderApps(false);
    });
    $("#quickSelect").addEventListener("click", selectUnused);
    $("#bulkClear").addEventListener("click", () => {
      state.sel.clear();
      renderApps(false);
    });
    $("#bulkUninstall").addEventListener("click", uninstallSelected);
    $("#appList").addEventListener("click", (ev) => {
      const row = ev.target.closest(".app-row");
      if (!row) return;
      const id = row.dataset.id;
      const act = ev.target.closest("[data-act]");
      if (act) {
        if (act.dataset.act === "folder") openFolder(id);
        else if (act.dataset.act === "uninstall") uninstallOne(id);
        return;
      }
      if (ev.target.closest(".cbx")) return;
      const app = ((state.apps && state.apps.items) || []).find((a) => a.id === id);
      if (!app || app.protected) return;
      setSelected(id, !state.sel.has(id));
    });
    $("#appList").addEventListener("change", (ev) => {
      const cb = ev.target.closest(".cbx");
      if (!cb) return;
      setSelected(cb.dataset.id, cb.checked);
    });

    /* files */
    $("#fileSearch").addEventListener("input", (ev) => {
      clearTimeout(state._fileSearchTimer);
      state._fileSearchTimer = setTimeout(() => {
        state.fileQuery = ev.target.value;
        renderFiles(false);
      }, 120);
    });
    $("#fileFilters").addEventListener("click", (ev) => {
      const btn = ev.target.closest(".filter");
      if (!btn) return;
      setFileFilter(btn.dataset.ffilter);
    });
    $("#fileSortSel").addEventListener("change", (ev) => {
      state.fileSort = ev.target.value;
      renderFiles(false);
    });
    $("#fileSelectAll").addEventListener("change", (ev) => {
      const on = ev.target.checked;
      visibleFiles().forEach((f) => (on ? state.fileSel.add(f.id) : state.fileSel.delete(f.id)));
      renderFiles(false);
    });
    $("#fileQuickSelect").addEventListener("click", selectLargeFiles);
    $("#fileBulkClear").addEventListener("click", () => {
      state.fileSel.clear();
      renderFiles(false);
    });
    $("#fileBulkDelete").addEventListener("click", () => confirmFileDelete());
    $("#fileList").addEventListener("click", (ev) => {
      const row = ev.target.closest(".file-row");
      if (!row) return;
      const id = row.dataset.id;
      const act = ev.target.closest("[data-act]");
      if (act) {
        if (act.dataset.act === "folder") openFileFolder(id);
        else if (act.dataset.act === "delete") confirmFileDelete([id]);
        return;
      }
      if (ev.target.closest(".cbx")) return;
      setFileSelected(id, !state.fileSel.has(id));
    });
    $("#fileList").addEventListener("change", (ev) => {
      const cb = ev.target.closest(".cbx");
      if (!cb) return;
      setFileSelected(cb.dataset.id, cb.checked);
    });

    /* about */
    $("#licenseBtn").addEventListener("click", () => showAbout("license"));
    $("#privacyBtn").addEventListener("click", () => showAbout("privacy"));

    /* modals */
    $("#modalX").addEventListener("click", closeModal);
    $("#modal").addEventListener("click", (ev) => {
      if (ev.target === $("#modal")) closeModal();
    });
    $("#progHide").addEventListener("click", hideProgress);
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") {
        if (!$("#modal").hidden) closeModal();
        else if (!$("#progress").hidden && !$("#progHide").hidden) hideProgress();
      }
    });

    /* load */
    const startTab = (params.get("tab") || location.hash.replace("#", "") || "").toLowerCase();
    if (["overview", "ram", "apps", "files", "cleanup"].includes(startTab)) go(startTab);
    loadSystem();
    loadJunk();
    loadApps();
    loadFiles();
    loadProcs(true);
    setInterval(heartbeat, 7000);
    setInterval(() => {
      if (state.tab === "overview" || state.tab === "ram") loadSystem(true);
    }, 6000);
    setInterval(() => {
      if (state.tab === "ram") loadProcs(true);
    }, 5000);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) {
        heartbeat();
        loadSystem(true);
      }
    });

    /* Closing the app window stops the local service a few seconds later. */
    window.addEventListener("pagehide", () => {
      try {
        fetch("/api/bye", {
          method: "POST",
          headers: { "X-HyperClean": "1" },
          body: "{}",
          keepalive: true,
        }).catch(() => {});
      } catch {
        /* ignore */
      }
    });
  }

  async function fullClean() {
    await boostMemory();
    const safeIds = (state.junk && state.junk.items ? state.junk.items : [])
      .filter((i) => i.safety === "safe" && i.done && i.size > 1024)
      .map((i) => i.id);
    if (safeIds.length) {
      state.junkSel = new Set(safeIds);
      updateJunkBulk();
      await runClean(safeIds);
    } else {
      toast("No junk files to clean", "ok");
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
