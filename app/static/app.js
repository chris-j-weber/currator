/* Currator – Oberfläche. Ohne Build-Schritt und ohne externe Bibliotheken. */
"use strict";

// ------------------------------------------------------------------ Helfer
const $ = (s, r = document) => r.querySelector(s);
const ICONS = {
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
  logo: '<path d="M18.6 6.6A8.6 8.6 0 1 0 18.6 17.4"/><path d="M15.6 9.2A4.4 4.4 0 1 0 15.6 14.8"/>',
  headphones: '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/>',
  film: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 3v18M17 3v18M3 8h4M3 16h4M17 8h4M17 16h4M3 12h18"/>',
  tv: '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="m17 2-5 5-5-5"/>',
  music: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  folderAudio: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M11 16v-4l4-1v4"/><circle cx="10" cy="16" r="1"/><circle cx="14" cy="15" r="1"/>',
  upload: '<path d="M12 15V3"/><path d="m7 8 5-5 5 5"/><path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
  inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5.1 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.5-6.9A2 2 0 0 0 16.8 4H7.2a2 2 0 0 0-1.7 1.1z"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  alert: '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
  x: '<path d="M18 6 6 18M6 6l12 12"/>',
  chev: '<path d="m9 18 6-6-6-6"/>',
  back: '<path d="M19 12H5M12 19l-7-7 7-7"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
  image: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/>',
  drive: '<path d="M22 12H2"/><path d="M5.5 5.1 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.5-6.9A2 2 0 0 0 16.8 4H7.2a2 2 0 0 0-1.7 1.1z"/><path d="M6 16h.01M10 16h.01"/>',
  play: '<path d="m6 3 14 9-14 9z"/>',
  refresh: '<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  sparkle: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  flag: '<path d="M4 22V4"/><path d="M4 4h13l-2 4 2 4H4"/>',
  bookmark: '<path d="M6 3h12v18l-6-4-6 4z"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  trash: '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
  link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
  pause: '<path d="M8 5v14M16 5v14"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  rows: '<rect x="3" y="4" width="5" height="5" rx="1"/><rect x="3" y="15" width="5" height="5" rx="1"/><path d="M11 6.5h10M11 17.5h10"/>',
};
function icon(name, cls = "") {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "i " + cls); s.innerHTML = ICONS[name] || "";
  return s;
}
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else if (k === "style" && typeof v === "object") Object.assign(el.style, v);
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if ((k === "placeholder" || k === "title") && typeof v === "string") el.setAttribute(k, T(v));
    else if (k in el && k !== "list") { try { el[k] = v; } catch (e) { el.setAttribute(k, v); } }
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of kids.flat(Infinity)) if (c != null && c !== false) el.append(c instanceof Node ? c : document.createTextNode(T(String(c))));
  return el;
}
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const hms = s => { s = Math.round(s || 0); return `${Math.floor(s / 3600)}:${String(Math.floor(s % 3600 / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; };
const size = b => b > 1e9 ? (b / 1e9).toFixed(2) + " GB" : b > 1e6 ? (b / 1e6).toFixed(1) + " MB" : Math.round((b || 0) / 1e3) + " KB";
const base = p => String(p || "").split(/[\\/]/).filter(Boolean).pop() || p;
const imgUrl = p => "/api/image?path=" + encodeURIComponent(p);
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } },
};

async function api(method, url, body, raw) {
  const opt = { method, headers: {} };
  if (body !== undefined) {
    if (raw) opt.body = body; else { opt.body = JSON.stringify(body); opt.headers["Content-Type"] = "application/json"; }
  }
  const r = await fetch(url, opt);
  const ct = r.headers.get("content-type") || "";
  const data = ct.includes("json") ? await r.json() : await r.text();
  if (!r.ok) {
    const det = data && data.detail;
    const err = new Error(typeof det === "string" ? det : (typeof data === "string" && data) || r.statusText);
    err.status = r.status; err.detail = det; throw err;
  }
  return data;
}

function toast(msg, kind = "") {
  const t = h("div", { class: "toast " + kind }, icon(kind === "err" ? "alert" : kind === "ok" ? "check" : "info"), h("div", {}, msg));
  $("#toasts").append(t); setTimeout(() => t.remove(), kind === "err" ? 7000 : 3500);
}

function modal({ title, body, actions = [], wide = false }) {
  return new Promise(resolve => {
    const close = v => { ov.remove(); document.removeEventListener("keydown", onKey); resolve(v); };
    const onKey = e => { if (e.key === "Escape") close(null); };
    const ov = h("div", { class: "overlay", onclick: e => { if (e.target === ov) close(null); } },
      h("div", { class: "modal" + (wide ? " wide" : "") },
        h("div", { class: "modal-h" }, h("h3", {}, title), h("span", { class: "spacer" }),
          h("button", { class: "btn ghost icon-btn", onclick: () => close(null), title: "Schließen" }, icon("x"))),
        h("div", { class: "modal-b" }, body),
        actions.length ? h("div", { class: "modal-f" }, actions.map(a => h("button", { class: "btn " + (a.kind || ""), onclick: () => close(a.value) }, a.label))) : null));
    document.body.append(ov); document.addEventListener("keydown", onKey);
  });
}

// ------------------------------------------------------------------ Zustand
const S = {
  config: null, stats: null,
  imp: store.get("imp", { step: "quelle", quelle: "", tab: "nas", browse: "", vorgaben: {}, itunes: true, defekt: true }),
  check: store.get("check", { pfad: "", modus: "auto", artist: "", alle: false }),
  plan: null, work: "", sel: 0, job: null, trotzdem: false, result: null, checkResult: null,
};
const saveImp = () => store.set("imp", { step: ["plan", "einpflegen"].includes(S.imp.step) ? "quelle" : S.imp.step, quelle: S.imp.quelle, tab: S.imp.tab,
  browse: S.imp.browse, vorgaben: S.imp.vorgaben, itunes: S.imp.itunes, defekt: S.imp.defekt });

// ------------------------------------------------------------------ Gerüst
// Ein Menüpunkt je Aufgabe; der Bereich (Hörbücher, Filme, Serien) wird oben in der Ansicht gewählt.
const MOD = { hoerbuecher: ["Hörbücher", "headphones"], filme: ["Filme", "film"], serien: ["Serien", "tv"] };
const FUNK = [
  { id: "einpflegen", label: "Einpflegen", icon: "inbox", mods: { hoerbuecher: "hoerbuecher/einpflegen", filme: "filme", serien: "serien/einsortieren" } },
  { id: "bestand", label: "Bestand prüfen", icon: "shield", mods: { hoerbuecher: "hoerbuecher/pruefen", filme: "filme/bestand", serien: "serien/bestand" }, auch: { "filme/struktur": "filme" } },
  { id: "neu", label: "Neu & fehlend", icon: "sparkle", mods: { hoerbuecher: "hoerbuecher/folgen", serien: "serien" } },
  { id: "qualitaet", label: "Qualität", icon: "target", mods: { hoerbuecher: "hoerbuecher/qualitaet", filme: "filme/aufloesung", serien: "serien/aufloesung" } },
  { id: "kombinieren", label: "Fassungen kombinieren", icon: "music", mods: { filme: "filme/tonspur", serien: "serien/tonspur" } },
];
function funkVon(id) {
  for (const f of FUNK) {
    for (const [m, r] of Object.entries(f.mods)) if (r === id) return [f, m];
    if (f.auch && f.auch[id]) return [f, f.auch[id]];
  }
  return null;
}
const NAV = [
  { h: "", items: [{ id: "", label: "Übersicht", icon: "home" }, { id: "downloads", label: "Downloads", icon: "inbox" }] },
  { h: "Bibliothek", items: FUNK.map(f => ({ id: "f/" + f.id, label: f.label, icon: f.icon })) },
  { h: "Plex", items: [{ id: "plex", label: "Läuft gerade", icon: "play" }, { id: "verlauf", label: "Zuletzt gespielt", icon: "clock" }, { id: "merkliste", label: "Merkliste", icon: "bookmark" }] },
  { h: "Demnächst", items: [{ id: "musik", label: "Musik", icon: "music", soon: true }] },
  { h: "System", items: [{ id: "aufgaben", label: "Aufgaben", icon: "list" }, { id: "einstellungen", label: "Einstellungen", icon: "drive" }] },
];

function shell() {
  const side = h("aside", { class: "side", id: "side" },
    h("div", { class: "brand" }, h("div", { class: "logo" }, icon("logo")), h("div", {}, "Currator", h("small", {}, "NAS-Medien ordnen"))),
    NAV.map(g => [g.h ? h("div", { class: "nav-h" }, g.h) : null,
      h("nav", { class: "nav" }, g.items.map(it => h("a", { href: "#/" + it.id, "data-id": it.id, onclick: () => $("#side").classList.remove("open") },
        icon(it.icon), it.label, it.soon ? h("span", { class: "badge" }, "bald") : null)))]),
    h("div", { class: "side-foot" }, h("div", { id: "jobchip" }),
      h("div", { class: "accents", id: "accents" }),
      h("button", { class: "btn ghost", onclick: toggleTheme, id: "themebtn" }, icon("moon"), "Hell / Dunkel"),
      h("div", { class: "seg lang", title: "Sprache" }, ["de", "en"].map(l => h("button", { class: LANG === l ? "on" : "", onclick: () => { if (LANG !== l) setLang(l); } }, l.toUpperCase()))),
      h("div", { class: "small muted", style: { padding: "0 10px" }, id: "ver" })));
  const top = h("div", { class: "topbar" }, h("button", { class: "btn ghost icon-btn", onclick: () => $("#side").classList.toggle("open") }, icon("menu")),
    h("div", { class: "logo", style: { width: "26px", height: "26px" } }, icon("logo")), h("b", {}, "Currator"));
  $("#app").append(h("div", { class: "shell" }, side, h("div", {}, top, h("main", { class: "main", id: "main" }))));
}

const ACCENTS = [["indigo", "Indigo", "#6366f1"], ["blau", "Blau", "#3b82f6"], ["smaragd", "Smaragd", "#10b981"], ["rose", "Rosé", "#ec4899"], ["bernstein", "Bernstein", "#f59e0b"]];
function renderAccents() {
  const cur = document.documentElement.dataset.accent || "indigo";
  $("#accents").replaceChildren(...ACCENTS.map(([id, name, col]) => h("button", { class: cur === id ? "on" : "", title: "Farbe: " + name, style: { background: col },
    onclick: () => { document.documentElement.dataset.accent = id; try { localStorage.setItem("accent", id); } catch (e) { } renderAccents(); } })));
}

function toggleTheme() {
  const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
  const nxt = cur === "light" ? "dark" : "light";
  document.documentElement.dataset.theme = nxt; store.set("theme", nxt); try { localStorage.setItem("theme", nxt); } catch (e) { }
}

function pageHead(title, sub, crumb, ...right) {
  return h("div", { class: "page-h" }, h("div", { class: "grow" }, crumb ? h("div", { class: "crumb" }, crumb) : null, h("h1", {}, title), sub ? h("p", {}, sub) : null), ...right);
}

let pollJobs = null;
async function refreshJobChip() {
  try {
    const js = await api("GET", "/api/jobs");
    const run = js.filter(j => ["läuft", "wartet"].includes(j.status));
    $("#jobchip").replaceChildren(run.length ? h("a", { class: "jobchip", href: "#/aufgaben" }, h("span", { class: "spin" }), `${run.length} Aufgabe${run.length > 1 ? "n" : ""} läuft`) : "");
  } catch (e) { }
}

// ------------------------------------------------------------------ Router
const ROUTES = {
  "": viewHome, "hoerbuecher/einpflegen": viewImport, "hoerbuecher/pruefen": viewCheck, "aufgaben": viewJobs, "einstellungen": viewSettings, "plex": viewPlex, "merkliste": viewMerk,
  "filme": viewFilme, "filme/struktur": viewUmbau, "hoerbuecher/folgen": viewFolgen, "serien": viewSerien, "musik": () => viewSoon("musik"),
  "verlauf": viewVerlauf, "downloads": viewDownloads, "filme/aufloesung": m => viewQual(m, "filme"), "serien/aufloesung": m => viewQual(m, "serien"), "filme/tonspur": m => viewTon(m, "filme"), "serien/tonspur": m => viewTon(m, "serien"),
  "serien/einsortieren": viewSerienEin, "filme/bestand": m => viewBestand(m, "filme"), "serien/bestand": m => viewBestand(m, "serien"), "hoerbuecher/qualitaet": viewHq,
};
let viewTimer = null;                 // Aktualisierung der gerade sichtbaren Ansicht; route() beendet sie
function route() {
  const id = location.hash.replace(/^#\/?/, "");
  const wahl = store.get("mod", {});
  if (id.startsWith("f/")) {                                   // Menüpunkt einer Aufgabe: zum zuletzt benutzten Bereich
    const f = FUNK.find(x => "f/" + x.id === id);
    if (f) { location.replace("#/" + (f.mods[wahl[f.id]] || Object.values(f.mods)[0])); return; }
  }
  const fm = funkVon(id);
  document.querySelectorAll(".nav a").forEach(a => a.classList.toggle("active", a.dataset.id === (fm ? "f/" + fm[0].id : id)));
  const main = $("#main"); main.replaceChildren(); window.scrollTo(0, 0);
  clearInterval(viewTimer); viewTimer = null;
  if (fm) {
    const [f, akt] = fm;
    if (wahl[f.id] !== akt) { wahl[f.id] = akt; store.set("mod", wahl); }
    main.append(h("div", { class: "seg modseg" }, Object.entries(f.mods).map(([m, r]) =>
      h("button", { class: m === akt ? "on" : "", onclick: () => { location.hash = "#/" + r; } }, icon(MOD[m][1]), MOD[m][0]))));
  }
  (ROUTES[id] || viewHome)(main);
}

// ------------------------------------------------------------------ Übersicht
const CAT_ICON = { hoerbuecher: "headphones", filme: "film", serien: "tv", musik: "music" };
async function viewHome(main) {
  main.append(pageHead("Übersicht", "Medien auf dem NAS prüfen, taggen und einsortieren."));
  const hero = h("div", { class: "hero" }, h("h2", {}, "Neues einsortieren"),
    h("p", {}, "Hörbücher, Filme und Serien prüfen, sauber benennen und in die Bibliothek einsortieren. Currator zeigt außerdem, was fehlt, was neu erschienen ist und was gerade läuft."),
    h("div", { class: "row wrap" }, h("a", { class: "btn primary lg", href: "#/hoerbuecher/einpflegen" }, icon("headphones"), "Hörbuch einpflegen"),
      h("a", { class: "btn primary lg", href: "#/filme" }, icon("film"), "Film einsortieren"),
      h("a", { class: "btn lg", href: "#/serien" }, icon("tv"), "Neue Episoden"),
      h("a", { class: "btn lg", href: "#/merkliste" }, icon("bookmark"), "Merkliste")));
  const cats = h("div", { class: "grid cols-4", style: { marginTop: "16px" } });
  const sys = h("div", { class: "card", style: { marginTop: "16px" } }, h("h2", {}, icon("drive"), "System"));
  const np = h("div", {});
  main.append(hero, np, cats, sys);
  if (Object.values(S.config.kategorien).some(c => c.aktiv && !c.vorhanden))
    hero.after(h("div", { class: "card", style: { marginTop: "16px" } }, h("div", { class: "iss warn" }, icon("info"), h("span", {}, "Mindestens ein Ordner ist nicht erreichbar oder noch nicht festgelegt. ", h("a", { href: "#/einstellungen" }, "Zu den Einstellungen")))));
  homePlex(np);
  try { S.config = await api("GET", "/api/config"); } catch (e) { }      // Erreichbarkeit der Ordner bei jedem Aufruf neu prüfen
  const st = await api("GET", "/api/stats?refresh=" + (Object.values(S.config.kategorien).some(c => c.aktiv && !c.vorhanden) ? "true" : "false")).catch(() => ({}));
  for (const [k, c] of Object.entries(S.config.kategorien)) {
    const s = st[k] || {};
    const EINHEIT = { hoerbuecher: ["Alben", "Autoren/Serien"], filme: ["Filme", "Kategorien"], serien: ["Serien", "Gruppen"] };
    const num = EINHEIT[k] && s.vorhanden && s.alben ? h("div", {}, h("span", { class: "num" }, s.alben), h("span", { class: "muted" }, ` ${EINHEIT[k][0]} · ${s.gruppen} ${EINHEIT[k][1]}`)) : null;
    const neu = s.neueste || [];
    const strip = neu.length
      ? h("div", { class: "strip" }, neu.map(a => h("div", { class: "fi", title: `${a.autor} – ${a.name}` }, icon(CAT_ICON[k]),
          h("img", { loading: "lazy", alt: "", src: a.bild || "/api/vorschau?path=" + encodeURIComponent(a.pfad),
            onload: ev => { if (ev.target.naturalWidth) ev.target.parentNode.classList.add("has-img"); }, onerror: ev => ev.target.remove() }))),
          h("span", { class: "strip-l" }, k === "serien" ? "mit neuen Episoden zuerst" : "zuletzt hinzugefügt"))
      : h("div", { class: "strip leer" }, icon(CAT_ICON[k]));
    cats.append(h(c.aktiv ? "a" : "div", { class: "card cat" + (c.aktiv ? "" : " off"), href: c.aktiv ? (k === "filme" ? "#/filme" : k === "serien" ? "#/serien" : "#/hoerbuecher/einpflegen") : null, style: { color: "inherit", textDecoration: "none" } },
      strip,
      h("div", { class: "row" }, h("div", { class: "ic" }, icon(CAT_ICON[k])), h("span", { class: "spacer" }),
        c.aktiv ? (c.vorhanden ? h("span", { class: "badge ok" }, h("i", { class: "dot" }), "verbunden") : h("span", { class: "badge err" }, "Ordner fehlt")) : h("span", { class: "badge" }, "geplant")),
      h("div", {}, h("div", { style: { fontWeight: 650, fontSize: "16px" } }, c.name), num || h("div", { class: "muted small" }, c.aktiv ? "" : "Werkzeuge folgen")),
      h("div", { class: "mono muted ellipsis", title: c.lib }, c.lib)));
  }
  const cfg = S.config;
  sys.append(h("dl", { class: "kv" },
    h("dt", {}, "Downloads Hörbücher"), h("dd", { class: "mono break" }, cfg.downloads),
    h("dt", {}, "Downloads Filme"), h("dd", { class: "mono break" }, cfg.film_downloads),
    h("dt", {}, "Backup alter Hörbuch-Fassungen"), h("dd", { class: "mono break" }, cfg.backup),
    h("dt", {}, "Defektprüfung"), h("dd", {}, cfg.ffmpeg ? h("span", { class: "badge ok" }, "ffmpeg – alle Formate werden dekodiert") : h("span", { class: "badge warn" }, "ohne ffmpeg – nur MP3-Framestruktur")),
    h("dt", {}, "Zugriffsschutz"), h("dd", {}, cfg.passwort ? h("span", { class: "badge ok" }, "Passwort aktiv") : h("span", { class: "badge warn" }, "kein Passwort (APP_PASSWORD)")),
    h("dt", {}, "Version"), h("dd", {}, cfg.version)));
}

// ------------------------------------------------------------------ Datei-Browser
function thumbBox(path, iconName) {
  const box = h("div", { class: "fi" }, icon(iconName));
  const img = h("img", { loading: "lazy", alt: "", src: "/api/vorschau?path=" + encodeURIComponent(path),
    onload: () => { if (img.naturalWidth) box.classList.add("has-img"); else img.remove(); }, onerror: () => img.remove() });
  box.prepend(img);
  return box;
}

function fileBrowser({ start, onPick, pickLabel = "Wählen" }) {
  const wrap = h("div", { class: "browser" });
  let view = store.get("ansicht", "kacheln");
  let cur = start || "", first = true;
  async function load(path) {
    let d;
    try { d = await api("GET", "/api/browse?path=" + encodeURIComponent(path || "")); }
    catch (e) { if (!first) toast(e.message, "err"); first = false; if (path) return load(""); return; }
    first = false;
    cur = d.path; wrap.dispatchEvent(new CustomEvent("nav", { detail: cur }));
    const roots = d.roots || S.config.roots;
    const top = h("div", { class: "browser-top" }, h("div", { class: "roots" },
      roots.map(r => h("button", { class: "chip" + (d.root && d.root.path === r.path ? " on" : "") + (r.vorhanden === false ? " off" : ""), onclick: () => load(r.path) }, icon("drive"), r.name))),
      h("span", { class: "spacer" }),
      h("div", { class: "seg" }, [["liste", "rows", "Liste"], ["kacheln", "grid", "Kacheln"]].map(([v, ic, t]) =>
        h("button", { class: view === v ? "on" : "", title: t, style: { padding: "0 9px" }, onclick: () => { view = v; store.set("ansicht", v); load(cur); } }, icon(ic)))),
      d.path ? h("button", { class: "btn sm primary", onclick: () => onPick(d.path) }, icon("check"), "Diesen Ordner " + pickLabel.toLowerCase()) : null);
    const kids = [top];
    if (d.path) {
      const crumbs = h("div", { class: "path" });
      const rp = d.root ? d.root.path : "";
      crumbs.append(h("a", { href: "#", onclick: e => { e.preventDefault(); load(rp); } }, d.root ? d.root.name : "/"));
      const rel = d.path.slice(rp.length).split(/[\\/]/).filter(Boolean);
      let acc = rp;
      for (const part of rel) {
        acc += (acc.endsWith("/") || acc.endsWith("\\") ? "" : (rp.includes("\\") ? "\\" : "/")) + part;
        const p = acc; crumbs.append(icon("chev"), h("a", { href: "#", onclick: e => { e.preventDefault(); load(p); } }, part));
      }
      kids.push(crumbs);
      const list = h("div", { class: "list" + (view === "kacheln" ? " grid" : "") });
      if (d.parent) list.append(h("div", { class: "item wide", onclick: () => load(d.parent) }, h("div", { class: "fi" }, icon("back")), h("div", { class: "nm muted" }, "Eine Ebene höher")));
      for (const o of d.ordner) {
        const meta = [o.audio ? `${o.audio} Audiodateien` : "", o.ordner ? `${o.ordner} Ordner` : ""].filter(Boolean).join(" · ") || "leer";
        list.append(h("div", { class: "item" + (o.audio ? " audio" : ""), onclick: () => load(o.path) },
          thumbBox(o.path, o.audio ? "folderAudio" : "folder"),
          h("div", { class: "grow" }, h("div", { class: "nm ellipsis", title: o.name }, o.name), h("div", { class: "small muted" }, meta)),
          h("button", { class: "btn sm", onclick: e => { e.stopPropagation(); onPick(o.path); } }, pickLabel)));
      }
      const f = d.dateien;
      if (!d.ordner.length && !(f.audio + f.bilder + f.sonst)) list.append(h("div", { class: "empty", style: { gridColumn: "1 / -1" } }, "Dieser Ordner ist leer."));
      if (f.audio + f.bilder + f.sonst) list.append(h("div", { class: "item wide", style: { cursor: "default" } }, h("div", { class: "fi" }, icon("file")),
        h("div", { class: "small muted" }, `Hier direkt: ${f.audio} Audiodateien, ${f.bilder} Bilder, ${f.sonst} sonstige · ${size(f.groesse)}`)));
      kids.push(list);
    } else {
      kids.push(h("div", { class: "empty" }, "Oben einen Bereich wählen."));
    }
    wrap.replaceChildren(...kids);
  }
  load(cur);
  return wrap;
}

// ------------------------------------------------------------------ Job-Konsole
function lineClass(s) {
  const t = s.trim();
  if (/^(FEHLER|ABBRUCH|defekt)/.test(t) || t.startsWith("FEHLER")) return "e";
  if (/^(ÜBERSPRUNGEN|Hinweis|Warte)/.test(t)) return "w";
  if (/^==/.test(t)) return "h";
  if (/0 Fehler|eingepflegt|Plan fertig|Quelle entfernt|kopiert nach/.test(t)) return "o";
  return "";
}
function streamJob(id, cons, onEnd) {
  let n = 0, done = false;
  const add = s => { n++; cons.append(h("div", { class: lineClass(s) }, s)); cons.scrollTop = cons.scrollHeight; };
  const finish = async info => { if (done) return; done = true; const full = await api("GET", "/api/jobs/" + id).catch(() => null); refreshJobChip(); onEnd(full || info); };
  const es = new EventSource(`/api/jobs/${id}/events`);
  es.addEventListener("log", e => add(JSON.parse(e.data)));
  es.addEventListener("ende", e => { es.close(); finish(JSON.parse(e.data)); });
  es.onerror = () => {
    es.close(); if (done) return;
    const poll = async () => {
      const j = await api("GET", "/api/jobs/" + id).catch(() => null);
      if (!j) return setTimeout(poll, 2000);
      j.log.slice(n).forEach(add);
      if (["läuft", "wartet"].includes(j.status)) setTimeout(poll, 1500); else finish(j);
    };
    poll();
  };
  refreshJobChip();
  return () => es.close();
}

// ------------------------------------------------------------------ Hörbücher: Einpflegen
const STEPS = [["quelle", "Quelle"], ["analyse", "Analyse"], ["plan", "Prüfen & anpassen"], ["einpflegen", "Einpflegen"]];
function stepper() {
  const idx = STEPS.findIndex(s => s[0] === S.imp.step);
  return h("div", { class: "steps" }, STEPS.map(([id, l], i) => h("div", { class: "step" + (i === idx ? " on" : i < idx ? " done" : "") },
    h("b", {}, i < idx ? icon("check") : i + 1), l)));
}
function go(step) { S.imp.step = step; saveImp(); route(); }

function viewImport(main) {
  main.append(pageHead("Hörbücher einpflegen", "Prüfen, taggen und in die Bibliothek einsortieren.", [icon("headphones"), "Hörbücher"],
    S.imp.step !== "quelle" && S.imp.step !== "analyse" && S.imp.step !== "einpflegen" ? h("button", { class: "btn", onclick: () => { S.plan = null; go("quelle"); } }, icon("back"), "Neue Quelle") : null));
  main.append(stepper());
  ({ quelle: impSource, analyse: impAnalyse, plan: impPlan, einpflegen: impApply }[S.imp.step] || impSource)(main);
}

function impSource(main) {
  const picked = h("div");
  const renderPicked = () => picked.replaceChildren(h("div", { class: "selected-bar" + (S.imp.quelle ? " on" : "") },
    h("div", { class: "fi" }, icon(S.imp.quelle ? "folderAudio" : "folder")),
    h("div", { class: "grow" }, h("div", { class: "small muted" }, "Gewählte Quelle"), h("div", { class: "mono break" }, S.imp.quelle || "noch keine – unten einen Ordner wählen oder hochladen")),
    S.imp.quelle ? h("button", { class: "btn ghost sm", onclick: async () => {
      try { const d = await api("GET", "/api/hoerbuecher/plan?quelle=" + encodeURIComponent(S.imp.quelle)); S.plan = d.plan; S.work = d.work; S.sel = 0; go("plan"); }
      catch (e) { toast("Kein gespeicherter Plan für diese Quelle.", "err"); }
    } }, "Letzten Plan laden") : null,
    h("button", { class: "btn primary lg", disabled: !S.imp.quelle, onclick: startPlan }, icon("play"), "Analysieren")));
  renderPicked();
  const pick = p => { S.imp.quelle = p; saveImp(); renderPicked(); toast("Quelle gewählt: " + base(p), "ok"); };

  const tabBody = h("div", { style: { marginTop: "14px" } });
  const seg = h("div", { class: "seg" });
  const tabs = [["nas", "Vom NAS", "drive"], ["upload", "Hochladen", "upload"]];
  const showTab = () => {
    seg.replaceChildren(...tabs.map(([id, l, ic]) => h("button", { class: S.imp.tab === id ? "on" : "", onclick: () => { S.imp.tab = id; saveImp(); showTab(); } }, icon(ic), l)));
    if (S.imp.tab === "nas") {
      const fb = fileBrowser({ start: S.imp.browse || S.config.downloads, onPick: pick });
      fb.addEventListener("nav", e => { S.imp.browse = e.detail; saveImp(); });
      tabBody.replaceChildren(fb);
    } else tabBody.replaceChildren(uploader(pick));
  };
  showTab();

  const v = S.imp.vorgaben;
  const inp = (k, ph) => h("input", { class: "inp", value: v[k] || "", placeholder: ph, oninput: e => { v[k] = e.target.value; saveImp(); } });
  const adv = h("details", { class: "box", style: { marginTop: "14px" } },
    h("summary", {}, icon("chev", "chev"), "Erweitert: Vorgaben und Optionen", h("span", { class: "spacer" }),
      Object.values(v).some(Boolean) ? h("span", { class: "badge accent" }, "Vorgaben aktiv") : null),
    h("div", { style: { padding: "14px" } },
      h("p", { class: "small muted", style: { marginTop: 0 } }, "Nur ausfüllen, wenn die automatische Erkennung danebenliegt. Titel, Folge und Cover gelten nur, wenn die Quelle genau ein Album enthält. Alles lässt sich auch nach der Analyse noch ändern."),
      h("div", { class: "form-grid" },
        h("label", { class: "f s3" }, "Autor / Serie", inp("autor", "automatisch")), h("label", { class: "f s3" }, "Titel", inp("titel", "automatisch")),
        h("label", { class: "f s2" }, "Folge (Serie)", inp("folge", "—")), h("label", { class: "f s2" }, "Jahr", inp("jahr", "automatisch")),
        h("label", { class: "f s2" }, "Sprecher", inp("sprecher", "automatisch"))),
      h("div", { class: "row wrap", style: { marginTop: "14px", gap: "22px" } },
        h("label", { class: "check" }, h("input", { type: "checkbox", checked: S.imp.itunes, onchange: e => { S.imp.itunes = e.target.checked; saveImp(); } }), "Jahr und Cover bei iTunes suchen"),
        h("label", { class: "check" }, h("input", { type: "checkbox", checked: S.imp.defekt, onchange: e => { S.imp.defekt = e.target.checked; saveImp(); } }), "Dateien auf Defekte prüfen (liest alles einmal komplett)"))));

  main.append(h("div", { class: "card" }, h("div", { class: "row wrap", style: { marginBottom: "4px" } }, h("h2", { style: { margin: 0 } }, "Quelle wählen"), h("span", { class: "spacer" }), seg), tabBody, adv),
    h("div", { style: { marginTop: "16px" } }, picked));
}

function uploader(onDone) {
  let items = [];           // {file, rel}
  const nameInp = h("input", { class: "inp", placeholder: "z. B. Autor - Titel" });
  const nameRow = h("label", { class: "f hidden", style: { marginTop: "14px" } }, "Ordnername für einzelne Dateien (Autor - Titel)", nameInp);
  const listEl = h("div", { class: "uplist hidden" });
  const info = h("div", { class: "small muted" });
  const startBtn = h("button", { class: "btn primary", disabled: true, onclick: doUpload }, icon("upload"), "Hochladen");
  const fileInp = h("input", { type: "file", multiple: true, class: "hidden", onchange: e => addFiles([...e.target.files].map(f => ({ file: f, rel: f.name }))) });
  const dirInp = h("input", { type: "file", multiple: true, webkitdirectory: true, class: "hidden", onchange: e => addFiles([...e.target.files].map(f => ({ file: f, rel: f.webkitRelativePath || f.name }))) });
  const drop = h("div", { class: "drop" },
    h("div", { class: "big" }, icon("upload")),
    h("div", { style: { fontWeight: 650, fontSize: "16px" } }, "Ordner, Dateien oder ZIP hierher ziehen"),
    h("div", { class: "muted", style: { margin: "4px 0 14px" } }, "Ordnerstruktur (CD-Unterordner) bleibt erhalten, ZIPs werden auf dem NAS entpackt."),
    h("div", { class: "row", style: { justifyContent: "center" } },
      h("button", { class: "btn", onclick: () => dirInp.click() }, icon("folder"), "Ordner wählen"),
      h("button", { class: "btn", onclick: () => fileInp.click() }, icon("file"), "Dateien wählen")), fileInp, dirInp);
  drop.addEventListener("dragover", e => { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", async e => {
    e.preventDefault(); drop.classList.remove("over");
    const entries = [...e.dataTransfer.items].map(i => i.webkitGetAsEntry && i.webkitGetAsEntry()).filter(Boolean);
    const out = [];
    const walk = (entry, path) => new Promise(res => {
      if (entry.isFile) entry.file(f => { out.push({ file: f, rel: path + f.name }); res(); }, () => res());
      else if (entry.isDirectory) {
        const rd = entry.createReader(); const all = [];
        const more = () => rd.readEntries(async ents => { if (!ents.length) { for (const x of all) await walk(x, path + entry.name + "/"); res(); } else { all.push(...ents); more(); } }, () => res());
        more();
      } else res();
    });
    for (const en of entries) await walk(en, "");
    addFiles(out);
  });
  function addFiles(list) {
    const skip = /(^|\/)(\.DS_Store|Thumbs\.db|desktop\.ini)$/i;
    items = items.concat(list.filter(x => !skip.test(x.rel)));
    const loose = items.some(x => !x.rel.includes("/") && !/\.zip$/i.test(x.rel));
    nameRow.classList.toggle("hidden", !loose);
    if (loose && !nameInp.value) {
      const first = items.find(x => !x.rel.includes("/"));
      nameInp.value = first ? first.rel.replace(/\.[^.]+$/, "").replace(/^\d+\s*[-_.]?\s*/, "").replace(/[\s_-]*\d+$/, "").trim() : "";
    }
    listEl.classList.toggle("hidden", !items.length);
    listEl.replaceChildren(...items.slice(0, 400).map(x => (x.row = h("div", { class: "upl" }, h("div", { class: "ellipsis mono", title: x.rel }, x.rel), h("div", { class: "small muted" }, size(x.file.size)), x.bar = h("div", { class: "bar" }, h("i"))))));
    const total = items.reduce((a, x) => a + x.file.size, 0);
    info.textContent = items.length ? T(`${items.length} Dateien · ${size(total)}` + (items.length > 400 ? " (Liste gekürzt)" : "")) : "";
    startBtn.disabled = !items.length;
  }
  async function doUpload() {
    const loose = items.some(x => !x.rel.includes("/") && !/\.zip$/i.test(x.rel));
    const folder = nameInp.value.trim().replace(/[\\/:*?"<>|]/g, "");
    if (loose && !folder) return toast("Bitte einen Ordnernamen für die einzelnen Dateien angeben.", "err");
    startBtn.disabled = true;
    try {
      const up = await api("POST", "/api/uploads");
      const total = items.reduce((a, x) => a + x.file.size, 0); let done = 0;
      for (const x of items) {
        const rel = (!x.rel.includes("/") && !/\.zip$/i.test(x.rel)) ? folder + "/" + x.rel : x.rel;
        await new Promise((res, rej) => {
          const xhr = new XMLHttpRequest();
          xhr.open("PUT", `/api/uploads/${up.id}/datei?pfad=${encodeURIComponent(rel)}`);
          xhr.upload.onprogress = e => { if (x.bar) x.bar.firstChild.style.width = (100 * e.loaded / e.total) + "%"; info.textContent = T(`Lade hoch … ${Math.round(100 * (done + e.loaded) / total)} %`); };
          xhr.onload = () => xhr.status < 300 ? res() : rej(new Error(xhr.responseText || xhr.statusText));
          xhr.onerror = () => rej(new Error("Verbindung unterbrochen"));
          xhr.send(x.file);
        });
        done += x.file.size; if (x.bar) x.bar.classList.add("ok");
      }
      info.textContent = T("Entpacke und prüfe …");
      const fin = await api("POST", `/api/uploads/${up.id}/fertig`);
      info.textContent = T(`Fertig: ${fin.dateien} Dateien, ${size(fin.groesse)} auf dem NAS.`);
      onDone(fin.path);
    } catch (e) { toast("Upload fehlgeschlagen: " + e.message, "err"); startBtn.disabled = false; }
  }
  return h("div", {}, drop, nameRow, listEl, h("div", { class: "row", style: { marginTop: "12px" } }, info, h("span", { class: "spacer" }),
    h("button", { class: "btn ghost", onclick: () => { items = []; addFiles([]); } }, "Leeren"), startBtn));
}

async function startPlan() {
  try {
    const j = await api("POST", "/api/hoerbuecher/plan", { quelle: S.imp.quelle, vorgaben: S.imp.vorgaben, itunes: S.imp.itunes, defektpruefung: S.imp.defekt });
    S.job = j.id; go("analyse");
  } catch (e) { toast(e.message, "err"); }
}

function impAnalyse(main) {
  const cons = h("div", { class: "console" });
  const status = h("div", { class: "row" }, h("span", { class: "spin" }), h("b", {}, "Analyse läuft …"), h("span", { class: "muted small" }, "Liest alle Dateien, gleicht mit der Bibliothek ab und sucht Metadaten."));
  const stop = h("button", { class: "btn sm", onclick: () => api("POST", `/api/jobs/${S.job}/stop`).then(() => toast("Wird nach dem aktuellen Album abgebrochen.")) }, icon("stop"), "Abbrechen");
  main.append(h("div", { class: "card" }, h("div", { class: "row", style: { marginBottom: "12px" } }, status, h("span", { class: "spacer" }), stop), cons));
  if (!S.job) return go("quelle");
  streamJob(S.job, cons, j => {
    if (j.status === "fertig" && j.result) { S.plan = j.result.plan; S.work = j.result.work; S.sel = 0; go("plan"); }
    else { status.replaceChildren(icon("alert"), h("b", {}, j.status === "abgebrochen" ? "Abgebrochen" : "Fehler: " + (j.error || ""))); stop.replaceWith(h("button", { class: "btn", onclick: () => go("quelle") }, icon("back"), "Zurück")); }
  });
}

// ---------- Plan-Ansicht
const AKT = { neu: ["ok", "neu"], ersetzen: ["info", "ersetzen"], identisch: ["ok", "identisch"], stopp: ["err", "stopp"] };
let previewTimer = null;
function selCover(e) { return (e.cover_kandidaten || []).find(c => c.datei === e.cover); }
function canGo(e) { if (e.aktion === "identisch") return !!(e.vergleich && e.vergleich.identisch); return e.aktion !== "stopp" && e.autor && e.titel && e.jahr && (S.trotzdem || !(e.offene_fehler || []).length); }

function impPlan(main) {
  if (!S.plan) return go("quelle");
  const list = h("div", { class: "albums" }), detail = h("div", { class: "col", style: { gap: "16px" } });
  const bar = h("div", { class: "actionbar" });
  main.append(h("div", { class: "plan" }, list, detail), bar);

  const renderList = () => list.replaceChildren(...S.plan.alben.map((e, i) => {
    const c = selCover(e), oe = (e.offene_fehler || []).length, hi = e.befund.hinweise.length;
    return h("div", { class: "alb" + (i === S.sel ? " on" : ""), onclick: () => { S.sel = i; renderList(); renderDetail(); } },
      c ? h("img", { src: imgUrl(c.datei), loading: "lazy" }) : h("div", { class: "noimg" }),
      h("div", { class: "grow" }, h("div", { class: "t ellipsis" }, e.album_tag), h("div", { class: "a ellipsis" }, e.autor),
        h("div", { class: "row", style: { gap: "6px", marginTop: "6px" } }, h("span", { class: "badge " + AKT[e.aktion][0] }, AKT[e.aktion][1]),
          oe ? h("span", { class: "badge err" }, `${oe} Fehler`) : null, hi ? h("span", { class: "badge warn" }, `${hi} Hinweis${hi > 1 ? "e" : ""}`) : null,
          h("span", { class: "small muted" }, `${e.dateien.length} · ${hms(e.laufzeit)}`))));
  }));

  const renderBar = () => {
    const ok = S.plan.alben.filter(canGo).length, n = S.plan.alben.length;
    bar.replaceChildren(h("div", {}, h("b", {}, `${ok} von ${n}`), h("span", { class: "muted" }, " Alben bereit zum Einpflegen")),
      h("label", { class: "check" }, h("input", { type: "checkbox", checked: S.trotzdem, onchange: e => { S.trotzdem = e.target.checked; renderBar(); } }), "auch Alben mit Fehlern"),
      h("span", { class: "spacer" }),
      S.work ? h("span", { class: "small muted mono ellipsis", style: { maxWidth: "340px" }, title: S.work }, "Plan: " + base(S.work)) : null,
      h("button", { class: "btn primary lg", disabled: !ok, onclick: confirmApply }, icon("inbox"), "Einpflegen …"));
  };

  const preview = () => {
    clearTimeout(previewTimer);
    previewTimer = setTimeout(async () => {
      try {
        const p = await api("POST", "/api/hoerbuecher/vorschau", { plan: S.plan });
        p.alben.forEach((n, i) => Object.assign(S.plan.alben[i], { ziel: n.ziel, offene_fehler: n.offene_fehler, erledigt: n.erledigt, ziel_existiert: n.ziel_existiert, album_tag: n.album_tag }));
        renderList(); renderComputed(); renderBar();
      } catch (e) { toast(e.message, "err"); }
    }, 250);
  };

  let computed = null;
  const renderComputed = () => {
    const e = S.plan.alben[S.sel]; if (!computed) return;
    const iss = [];
    (e.offene_fehler || []).forEach(t => iss.push(h("div", { class: "iss err" }, icon("alert"), h("span", {}, t))));
    (e.erledigt || []).forEach(t => iss.push(h("div", { class: "iss ok" }, icon("check"), h("span", {}, "erledigt: " + t))));
    e.befund.hinweise.forEach(t => iss.push(h("div", { class: "iss warn" }, icon("info"), h("span", {}, t))));
    computed.head.replaceChildren(h("div", { class: "small muted" }, e.autor), h("h2", {}, e.album_tag),
      h("div", { class: "row wrap", style: { gap: "6px" } }, h("span", { class: "badge " + AKT[e.aktion][0] }, AKT[e.aktion][1]), h("span", { class: "muted small" }, e.grund)),
      h("div", { class: "ziel" }, icon("target"), h("div", { class: "grow" }, h("div", { class: "small muted" }, e.aktion === "identisch" ? "Schon in der Bibliothek – nur der Download wird entfernt" : e.aktion === "ersetzen" ? "Ziel (alte Fassung wird nach Downloads/_Backup gesichert)" : "Ziel"),
        h("div", { class: "mono break" }, e.ziel), e.ziel_existiert ? h("div", { class: "small", style: { color: "var(--err)" } }, "Der Ordner existiert schon – Aktion „ersetzen“ wählen oder Titel ändern.") : null)));
    computed.issues.replaceChildren(...(iss.length ? iss : [h("div", { class: "iss ok" }, icon("check"), h("span", {}, "Keine Auffälligkeiten."))]));
    const c = selCover(e); computed.cover.src = c ? imgUrl(c.datei) : "";
  };

  const renderDetail = () => {
    const e = S.plan.alben[S.sel];
    const set = (k, val) => { e[k] = val; preview(); };
    const field = (k, label, cls, ph = "") => h("label", { class: "f " + cls }, label, h("input", { class: "inp", value: e[k] ?? "", placeholder: ph, oninput: ev => set(k, k === "nummer" ? (ev.target.value.trim() === "" ? null : ev.target.value.trim()) : ev.target.value) }));
    const coverImg = h("img", { class: "cover", alt: "" });
    const head = h("div", { class: "grow" });
    const issues = h("div", { class: "issues" });
    computed = { head, issues, cover: coverImg };

    const akt = h("div", { class: "seg aktion" });
    const renderAkt = () => akt.replaceChildren(...["neu", "ersetzen", "identisch", "stopp"].map(v => h("button", { "data-v": v, class: e.aktion === v ? "on" : "",
      disabled: (v === "ersetzen" && !e.bestehend) || (v === "identisch" && !(e.vergleich && e.vergleich.identisch)),
      title: v === "ersetzen" && !e.bestehend ? "keine vorhandene Fassung" : v === "identisch" && !(e.vergleich && e.vergleich.identisch) ? "Audiodaten sind nicht identisch mit einer vorhandenen Fassung" : "", onclick: () => { set("aktion", v); renderAkt(); } }, v)));
    renderAkt();

    const covers = h("div", { class: "covers" });
    const renderCovers = () => covers.replaceChildren(...e.cover_kandidaten.map(c => h("div", { class: "cv" + (c.datei === e.cover ? " on" : ""), onclick: () => { e.cover = c.datei; e.cover_kandidaten.forEach(x => x.gewaehlt = x === c); renderCovers(); preview(); } },
      h("img", { src: imgUrl(c.datei), loading: "lazy" }), h("span", { class: "tick" }, icon("check")),
      h("div", { class: "l" }, h("div", { class: "ellipsis", style: { fontWeight: 600 } }, c.quelle), h("div", { class: "muted" }, `${c.px[0]}×${c.px[1]}`)))),
      h("label", { class: "cv add" }, h("div", {}, icon("image"), h("div", {}, "Eigenes Bild"), h("div", { class: "muted" }, "jpg, png, webp")),
        h("input", { type: "file", accept: "image/*", class: "hidden", onchange: async ev => {
          const f = ev.target.files[0]; if (!f) return;
          try { const c = await api("POST", "/api/hoerbuecher/cover?work=" + encodeURIComponent(S.work), f, true); e.cover_kandidaten.push(c); e.cover = c.datei; e.cover_kandidaten.forEach(x => x.gewaehlt = x === c); renderCovers(); preview(); }
          catch (err) { toast(err.message, "err"); }
        } })));
    renderCovers();

    const v = e.vergleich;
    const cmp = v ? h("div", { class: "card" }, h("h2", {}, icon("refresh"), "Vergleich mit vorhandener Fassung"),
      h("div", { class: "small muted mono break", style: { marginBottom: "8px" } }, e.bestehend),
      h("table", { class: "t cmp" }, h("tr", {}, h("th", {}, ""), h("th", {}, "neu"), h("th", {}, "vorhanden")),
        [["Dateien", e.dateien.length, v.dateien], ["Laufzeit", hms(e.laufzeit), hms(v.laufzeit)], ["Format", e.formate.join("/"), v.formate.join("/")],
          ["Bitrate", e.bitrate + " kbit/s", v.bitrate + " kbit/s"], ["Jahr", e.jahr, v.jahr], ["Sprecher", e.sprecher, v.sprecher],
          ["Cover", selCover(e) ? selCover(e).px.join("×") : "–", v.cover_px.join("×")],
          ["Audiodaten", v.identisch === true ? "identisch" : v.identisch === false ? "verschieden" : "nicht verglichen", ""]].map(r => h("tr", {}, r.map((x, i) => h(i ? "td" : "td", { class: i ? "" : "muted" }, x || "–")))))) : null;

    const files = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), `Dateien (${e.dateien.length})`, h("span", { class: "spacer" }), h("span", { class: "small muted" }, "Titel: " + e.titel_modus)),
      h("div", { class: "box-body" }, h("table", { class: "t" }, h("tr", {}, h("th", {}, "Nr."), h("th", {}, "Titel"), h("th", {}, "Datei"), h("th", {}, "Ziel")),
        e.dateien.slice(0, 600).map(d => h("tr", {}, h("td", { class: "muted", style: { whiteSpace: "nowrap" } }, (d.disc ? d.disc + "/" : "") + d.track),
          h("td", { style: { minWidth: "180px" } }, h("input", { class: "inp", value: d.titel, oninput: ev => { d.titel = ev.target.value; } })),
          h("td", { class: "mono small ellipsis", style: { maxWidth: "260px" }, title: d.quelle }, d.quelle),
          h("td", { class: "mono small muted ellipsis", style: { maxWidth: "200px" } }, d.ziel === d.quelle ? "" : d.ziel))))));

    const extra = h("dl", { class: "kv" },
      h("dt", {}, "Quelle"), h("dd", { class: "mono break" }, e.quelle),
      h("dt", {}, "Laufzeit"), h("dd", {}, hms(e.laufzeit) + (e.laufzeit_nfo ? ` (laut nfo ${hms(e.laufzeit_nfo)})` : "")),
      h("dt", {}, "Format"), h("dd", {}, `${e.formate.join("/")} · ~${e.bitrate} kbit/s`),
      h("dt", {}, "Jahr aus"), h("dd", {}, e.jahr_quelle || "–"),
      h("dt", {}, "Sprecher aus"), h("dd", {}, e.sprecher_quelle || "–"),
      h("dt", {}, "iTunes"), h("dd", {}, e.itunes ? `${e.itunes.name} (${e.itunes.jahr})` : "kein Treffer"),
      e.loeschen.length ? [h("dt", {}, "wird gelöscht"), h("dd", { class: "small" }, e.loeschen.join(", "))] : null,
      e.ebooks.length ? [h("dt", {}, "E-Books"), h("dd", { class: "small" }, e.ebooks.join(", ") + " → Books-Bibliothek")] : null);

    detail.replaceChildren(
      h("div", { class: "card" }, h("div", { class: "detail-head" }, coverImg, head)),
      h("div", { class: "card" }, h("h2", {}, icon("sparkle"), "Metadaten"),
        h("div", { class: "form-grid" }, field("autor", "Autor / Serie", "s3"), field("titel", "Titel", "s3"),
          h("label", { class: "f s2" }, "Schema", h("select", { class: "inp", onchange: ev => set("modus", ev.target.value) },
            [["hoerbuch", "Hörbuch (Ordner = Titel)"], ["serie", "Serie (NNN - Serie - Titel)"]].map(([v2, l]) => h("option", { value: v2, selected: e.modus === v2 }, l)))),
          field("nummer", "Folge", "s1", "—"), field("jahr", "Jahr", "s1", "JJJJ"), field("sprecher", "Sprecher", "s2"),
          h("label", { class: "f s6" }, "Aktion", akt))),
      h("div", { class: "card" }, h("h2", {}, icon("image"), "Cover"), covers),
      h("div", { class: "card" }, h("h2", {}, icon("shield"), "Befund"), issues),
      ...[cmp, files, h("div", { class: "card" }, h("h2", {}, icon("info"), "Details"), extra)].filter(Boolean));
    renderComputed();
  };

  renderList(); renderDetail(); renderBar(); preview();
}

async function confirmApply() {
  const go_ = S.plan.alben.filter(canGo), skip = S.plan.alben.filter(e => !canGo(e));
  const body = h("div", { class: "col" },
    h("p", { style: { margin: 0 } }, `${go_.length} Album/Alben werden neu getaggt, mit Cover versehen, in die Bibliothek kopiert und danach aus der Quelle entfernt.`),
    h("div", { class: "issues" }, go_.map(e => h("div", { class: "iss " + (e.aktion === "ersetzen" ? "warn" : "ok") }, icon(e.aktion === "ersetzen" ? "refresh" : "check"),
      h("span", {}, h("b", {}, e.album_tag), " · " + e.autor, e.aktion === "ersetzen" ? h("div", { class: "small muted" }, "ersetzt die vorhandene Fassung, die alte wird gesichert")
        : e.aktion === "identisch" ? h("div", { class: "small muted" }, "identisch mit der vorhandenen Fassung – nur der Download wird entfernt, die Bibliothek bleibt unverändert") : null)))),
    skip.length ? [h("h3", { style: { margin: "8px 0 0" } }, "Übersprungen"), h("div", { class: "small muted" }, skip.map(e => e.album_tag + (e.aktion === "stopp" ? " (stopp)" : " (Fehler oder fehlende Angaben)")).join(", "))] : null);
  const ok = await modal({ title: "Einpflegen bestätigen", body, actions: [{ label: "Abbrechen", value: false }, { label: "Jetzt einpflegen", kind: "primary", value: true }] });
  if (!ok) return;
  const senden = async trotz => {
    const j = await api("POST", "/api/hoerbuecher/einpflegen", { plan: S.plan, trotzdem: S.trotzdem, itunes: S.imp.itunes, defektpruefung: S.imp.defekt, trotz_wiedergabe: trotz });
    S.job = j.id; S.result = null; go("einpflegen");
  };
  try { await senden(false); }
  catch (e) {
    if (e.status !== 409 || !e.detail || e.detail.grund !== "wiedergabe") { toast(e.message, "err"); return; }
    const weiter = await modal({ title: "Wird gerade abgespielt", body: h("div", { class: "col" },
      h("p", { style: { margin: 0 } }, "Plex spielt gerade aus einem der betroffenen Ordner ab. Einpflegen würde die Wiedergabe unterbrechen."),
      h("div", { class: "issues" }, e.detail.titel.map(t => h("div", { class: "iss warn" }, icon("play"), h("span", {}, t))))),
      actions: [{ label: "Abbrechen", value: false }, { label: "Trotzdem einpflegen", kind: "danger", value: true }] });
    if (weiter) { try { await senden(true); } catch (e2) { toast(e2.message, "err"); } }
  }
}

function impApply(main) {
  const cons = h("div", { class: "console" });
  const status = h("div", { class: "row" }, h("span", { class: "spin" }), h("b", {}, "Einpflegen läuft …"), h("span", { class: "muted small" }, "Die Seite darf geschlossen werden – die Aufgabe läuft auf dem Server weiter."));
  const res = h("div");
  main.append(res, h("div", { class: "card", style: { marginTop: "16px" } }, h("div", { class: "row", style: { marginBottom: "12px" } }, status), cons));
  if (!S.job) return go("quelle");
  streamJob(S.job, cons, j => {
    const r = j.result;
    status.replaceChildren(icon(j.status === "fertig" ? "check" : "alert"), h("b", {}, j.status === "fertig" ? "Abgeschlossen" : "Fehler: " + (j.error || j.status)));
    if (!r) return;
    const all = r.eingepflegt === r.gesamt;
    res.append(h("div", { class: "hero" }, h("h2", {}, all ? "Alles eingepflegt" : `${r.eingepflegt} von ${r.gesamt} Alben eingepflegt`),
      h("p", {}, all ? "Die Abschlussprüfung steht im Protokoll unten." : "Übersprungene Alben stehen im Protokoll unten, die Quelle dafür bleibt unverändert."),
      h("div", { class: "col", style: { gap: "6px", marginBottom: "16px" } }, r.ziele.map(z => h("div", { class: "row" }, icon("folderAudio"), h("span", { class: "mono break grow" }, z),
        h("button", { class: "btn sm", onclick: () => { S.check.pfad = z; store.set("check", S.check); location.hash = "#/hoerbuecher/pruefen"; } }, icon("shield"), "Prüfen")))),
      h("div", { class: "row wrap" }, h("button", { class: "btn primary", onclick: () => { S.plan = null; S.imp.quelle = ""; go("quelle"); } }, icon("inbox"), "Nächstes einpflegen"))));
  });
}

// ------------------------------------------------------------------ Hörbücher: Prüfen
function viewCheck(main) {
  const c = S.check;
  main.append(pageHead("Bibliothek prüfen", "Hörbuch-Ordner gegen die Tag-Konvention prüfen. Ändert nichts.", [icon("headphones"), "Hörbücher"]));
  const pathInp = h("input", { class: "inp mono", value: c.pfad || S.config.kategorien.hoerbuecher.lib, oninput: e => { c.pfad = e.target.value; store.set("check", c); } });
  const browseBtn = h("button", { class: "btn", onclick: async () => {
    let chosen = null;
    const fb = fileBrowser({ start: pathInp.value, pickLabel: "Prüfen", onPick: p => { chosen = p; $(".overlay .modal-f .btn.primary")?.click(); } });
    const r = await modal({ title: "Ordner wählen", body: fb, wide: true, actions: [{ label: "Abbrechen", value: false }, { label: "Übernehmen", kind: "primary", value: true }] });
    if (r && chosen) { pathInp.value = chosen; c.pfad = chosen; store.set("check", c); }
  } }, icon("folder"), "Durchsuchen");
  const out = h("div", { style: { marginTop: "16px" } });
  const run = h("button", { class: "btn primary", onclick: async () => {
    run.disabled = true;
    try {
      const j = await api("POST", "/api/hoerbuecher/pruefen", { pfad: pathInp.value, modus: c.modus, artist: c.artist, alle: c.alle });
      const cons = h("div", { class: "console", style: { maxHeight: "200px" } });
      out.replaceChildren(h("div", { class: "card" }, h("div", { class: "row", style: { marginBottom: "10px" } }, h("span", { class: "spin" }), h("b", {}, "Prüfung läuft …")), cons));
      streamJob(j.id, cons, info => { run.disabled = false; S.checkResult = info.result; renderReport(out, info); });
    } catch (e) { toast(e.message, "err"); run.disabled = false; }
  } }, icon("play"), "Prüfen");
  main.append(h("div", { class: "card" }, h("div", { class: "form-grid" },
    h("label", { class: "f s6" }, "Ordner (ganze Bibliothek, Autor/Serie oder einzelnes Album)", h("div", { class: "row" }, pathInp, browseBtn)),
    h("label", { class: "f s2" }, "Schema", h("select", { class: "inp", onchange: e => { c.modus = e.target.value; store.set("check", c); } },
      [["auto", "automatisch"], ["hoerbuch", "Hörbuch"], ["serie", "Serie"]].map(([v, l]) => h("option", { value: v, selected: c.modus === v }, l)))),
    h("label", { class: "f s2" }, "Artist (optional)", h("input", { class: "inp", value: c.artist, placeholder: "Name des Ordners über dem Album", oninput: e => { c.artist = e.target.value; store.set("check", c); } })),
    h("label", { class: "f s2", style: { justifyContent: "flex-end" } }, h("label", { class: "check", style: { height: "36px" } }, h("input", { type: "checkbox", checked: c.alle, onchange: e => { c.alle = e.target.checked; store.set("check", c); } }), "auch Alben ohne Befund"))),
    h("div", { class: "row", style: { marginTop: "14px" } }, h("span", { class: "spacer" }), run)), out);
}

function md(text) {
  const out = h("div", { class: "md" });
  let ul = null;
  const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/`(.+?)`/g, "<code>$1</code>");
  for (const line of text.split("\n")) {
    if (line.startsWith("- ")) {
      if (!ul) { ul = h("ul"); out.append(ul); }
      ul.append(h("li", { class: line.includes("**Fehler:**") ? "err" : line.includes("Hinweis:") ? "warn" : "", html: inline(line.slice(2)) }));
      continue;
    }
    ul = null;
    if (line.startsWith("### ")) out.append(h("h3", { html: inline(line.slice(4)) }));
    else if (line.startsWith("## ")) out.append(h("h2", { html: inline(line.slice(3)) }));
    else if (line.startsWith("# ") || line.startsWith("|") || line.startsWith("**") || line.startsWith("Stand ") || !line.trim()) continue;
    else out.append(h("p", { class: "small muted", html: inline(line) }));
  }
  return out;
}

function renderReport(out, info) {
  const r = info.result;
  if (!r) { out.replaceChildren(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, info.error || "Prüfung fehlgeschlagen")))); return; }
  const rows = r.head.filter(l => l.startsWith("| ") && !l.startsWith("| Art") && !l.startsWith("|---")).map(l => l.split("|").slice(1, -1).map(s => s.trim()));
  out.replaceChildren(h("div", { class: "card" },
    h("div", { class: "stats" },
      h("div", { class: "stat " + (r.fehler ? "err" : "ok") }, h("div", { class: "n" }, r.fehler), h("div", { class: "l" }, "Fehler")),
      h("div", { class: "stat " + (r.hinweise ? "warn" : "ok") }, h("div", { class: "n" }, r.hinweise), h("div", { class: "l" }, "Hinweise")),
      h("div", { class: "stat" }, h("div", { class: "n" }, `${r.alben_mit_befund}/${r.alben}`), h("div", { class: "l" }, "Alben mit Befund")),
      h("div", { class: "stat" }, h("div", { class: "n" }, r.dateien), h("div", { class: "l" }, "Dateien"))),
    !r.fehler && !r.hinweise ? h("div", { class: "iss ok" }, icon("check"), h("span", {}, "Keine Abweichungen von der Konvention.")) : null,
    rows.length ? h("table", { class: "t", style: { marginBottom: "8px" } }, h("tr", {}, h("th", {}, "Art"), h("th", {}, "Problem"), h("th", {}, "Alben")),
      rows.map(([a, p, n]) => h("tr", {}, h("td", {}, h("span", { class: "badge " + (a === "Fehler" ? "err" : "warn") }, a)), h("td", {}, p), h("td", {}, n)))) : null,
    md(r.report),
    h("div", { class: "small muted mono", style: { marginTop: "14px" } }, "Bericht gespeichert: " + r.out)));
}

// ------------------------------------------------------------------ Aufgaben
async function viewJobs(main) {
  main.append(pageHead("Aufgaben", "Analysen, Prüfungen und Einpflege-Läufe seit dem letzten Neustart.", null,
    h("button", { class: "btn", onclick: () => route() }, icon("refresh"), "Aktualisieren")));
  const js = await api("GET", "/api/jobs");
  if (!js.length) { main.append(h("div", { class: "card empty" }, "Noch keine Aufgaben.")); return; }
  const badge = s => h("span", { class: "badge " + ({ fertig: "ok", fehler: "err", abgebrochen: "warn", "läuft": "accent", wartet: "" }[s] || "") }, s === "läuft" ? h("span", { class: "spin", style: { width: "10px", height: "10px" } }) : null, s);
  main.append(h("div", { class: "col" }, js.map(j => h("div", { class: "card job" },
    h("div", { class: "grow" }, h("div", { class: "nm" }, j.title),
      h("div", { class: "small muted" }, new Date(j.created * 1000).toLocaleString(LOCALE) + " · " + hms((j.finished || Date.now() / 1000) - j.created))),
    badge(j.status),
    h("button", { class: "btn sm", onclick: async () => {
      const cons = h("div", { class: "console", style: { maxHeight: "60vh" } });
      const d = await api("GET", "/api/jobs/" + j.id);
      d.log.forEach(l => cons.append(h("div", { class: lineClass(l) }, l)));
      modal({ title: j.title, body: cons, wide: true });
    } }, "Protokoll")))));
}

// ------------------------------------------------------------------ Ignorieren (Folgen und Episoden)
function ignorierFilter(d, bereich, ek) {
  const set = new Set(d.ignoriert || []);
  const key = (s, e) => s.pfad + "|" + ek(e);
  for (const s of d.serien) {
    s.ign = 0;
    for (const k of ["angekuendigt", "neu", "fehlt"]) { const n = s[k].length; s[k] = s[k].filter(e => !set.has(key(s, e))); s.ign += n - s[k].length; }
    s.ignKeys = [...set].filter(x => x.startsWith(s.pfad + "|"));
  }
  return { key, setzen: async (keys, an) => { try { await api("POST", "/api/ignoriert", { bereich, schluessel: keys, an }); route(); } catch (e) { toast(e.message, "err"); } } };
}

// ------------------------------------------------------------------ Hörbücher: neue und fehlende Folgen
const datum = d => d ? d.split("-").reverse().join(".") : "";
async function viewFolgen(main) {
  const btn = h("button", { class: "btn", onclick: async () => {
    btn.disabled = true;
    try { const j = await api("POST", "/api/folgen/pruefen"); warte(j.id); } catch (e) { toast(e.message, "err"); btn.disabled = false; }
  } }, icon("refresh"), "Jetzt suchen");
  const warte = id => { viewTimer = setInterval(async () => {
    try { const j = await api("GET", "/api/jobs/" + id); if (!["läuft", "wartet"].includes(j.status)) { clearInterval(viewTimer); if (j.status !== "fertig") toast(j.error || "Suche fehlgeschlagen", "err"); route(); } } catch (e) { }
  }, 2000); };
  main.append(pageHead("Neue Folgen", "Vergleicht deine Hörspielserien täglich mit dem iTunes-Katalog. Zeigt nur an, lädt nichts herunter.", [icon("headphones"), "Hörbücher"], btn));
  let d;
  try { d = await api("GET", "/api/folgen"); } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  const laeuft = (await api("GET", "/api/jobs").catch(() => [])).find(j => j.kind === "folgen" && ["läuft", "wartet"].includes(j.status));
  if (laeuft) { btn.disabled = true; warte(laeuft.id); }
  if (!d.stand) { main.append(h("div", { class: "card empty" }, laeuft ? h("span", {}, h("span", { class: "spin" }), " Die erste Suche läuft …") : "Noch nicht gesucht. Die erste Suche startet kurz nach dem Start von allein.")); return; }
  const ign = ignorierFilter(d, "folgen", e => e.nr);
  const sum = k => d.serien.reduce((n, s) => n + s[k].length, 0);
  main.append(h("div", { class: "stats" },
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("angekuendigt")), h("div", { class: "l" }, "angekündigt")),
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("neu")), h("div", { class: "l" }, "neu erschienen")),
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("fehlt")), h("div", { class: "l" }, "ältere fehlen")),
    h("div", { class: "stat" }, h("div", { class: "n", style: { fontSize: "15px" } }, new Date(d.stand).toLocaleString(LOCALE, { dateStyle: "short", timeStyle: "short" })), h("div", { class: "l" }, "letzte Suche"))));
  const merken = async (s, e, grund) => {
    try {
      await api("POST", "/api/merkliste", { titel: `${s.name} ${String(e.nr).padStart(3, "0")} – ${e.titel}`, typ: "Hörspiel", grund, pfad: s.pfad, faellig: grund === "Künftiges Release" ? e.datum : "", notiz: e.url });
      toast("In der Merkliste eingetragen", "ok");
    } catch (x) { toast(x.message, "err"); }
  };
  const zeile = (s, e, art) => h("div", { class: "folge" },
    h("div", { class: "fi np-mini has-img" }, h("img", { loading: "lazy", alt: "", src: e.cover, onerror: ev => ev.target.remove() })),
    h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, h("span", { class: "mono muted" }, String(e.nr).padStart(3, "0") + " "), e.titel),
      h("div", { class: "small muted" }, (art === "angekuendigt" ? "erscheint " : "erschienen ") + datum(e.datum))),
    e.url ? h("a", { class: "btn sm ghost", href: e.url, target: "_blank", rel: "noopener" }, "Katalog") : null,
    h("button", { class: "btn sm", onclick: () => merken(s, e, art === "angekuendigt" ? "Künftiges Release" : "Folge oder Teil fehlt") }, icon("bookmark"), "Merken"),
    h("button", { class: "btn sm ghost", title: "Erledigt oder nicht gewünscht: nicht mehr anzeigen", onclick: () => ign.setzen([ign.key(s, e)], true) }, icon("check"), "Ignorieren"));
  const lazy = (det, body, fn) => det.addEventListener("toggle", () => { if (det.open && !body.childNodes.length) body.append(...fn().flat().filter(Boolean)); });
  const block = (s, k, titel, cls) => { if (!s[k].length) return null;
    const body = h("div", { class: "box-body folgen" });
    const det = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), titel, h("span", { class: "badge " + cls }, s[k].length), h("span", { class: "spacer" }),
      h("button", { class: "btn sm ghost", onclick: ev => { ev.preventDefault(); ign.setzen(s[k].map(e => ign.key(s, e)), true); } }, "Alle ignorieren")), body);
    lazy(det, body, () => [...s[k]].sort((a, b) => b.nr - a.nr).map(e => zeile(s, e, k)));
    return det; };
  const ordnung = s => -(s.angekuendigt.length * 1000 + s.neu.length * 100 + Math.min(s.fehlt.length, 99));
  const karte = s => {
    const zahl = (k, cls, wort) => s[k].length ? h("span", { class: "badge " + cls }, document.createTextNode(`${s[k].length} ${T(wort)}`)) : null;
    const body = h("div", { class: "box-body col", style: { gap: "10px" } });
    const det = h("details", { class: "box" }, h("summary", { class: "qsum" }, icon("chev", "chev"), thumbBoxMini(s.pfad),
      h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, document.createTextNode(s.name)),
        h("div", { class: "small muted", style: { fontWeight: 400 } }, document.createTextNode(`${s.anzahl} ${T("Folgen vorhanden, höchste")} ${s.hoechste}` + (s.quelle ? ` · ${T("Katalog")}: ${s.quelle[1]}` : "")))),
      zahl("angekuendigt", "accent", "angekündigt"), zahl("neu", "ok", "neu"), zahl("fehlt", "warn", s.fehlt.length === 1 ? "fehlt" : "fehlen"),
      s.fehler ? h("span", { class: "badge warn" }, "nicht zugeordnet") : null,
      !s.fehler && !s.angekuendigt.length && !s.neu.length && !s.fehlt.length && !s.luecken.length ? h("span", { class: "badge ok" }, icon("check"), "vollständig") : null), body);
    lazy(det, body, () => [
      s.fehler ? h("div", { class: "iss warn" }, icon("info"), h("span", {}, s.fehler)) : null,
      s.ign ? h("div", { class: "small muted" }, `${s.ign} ignoriert · `, h("a", { href: "#", onclick: ev => { ev.preventDefault(); ign.setzen(s.ignKeys, false); } }, "wieder anzeigen")) : null,
      block(s, "angekuendigt", "Angekündigt", "accent"), block(s, "neu", "Neu erschienen", "ok"), block(s, "fehlt", "Ältere Folgen fehlen", "warn"),
      s.luecken.length ? h("div", { class: "small muted" }, `Weitere Lücken ohne Angabe im Katalog: ${s.luecken.slice(0, 40).join(", ")}${s.luecken.length > 40 ? " …" : ""}`) : null,
      !body.childNodes.length && !s.fehler && !s.ign && !s.angekuendigt.length && !s.neu.length && !s.fehlt.length && !s.luecken.length ? h("div", { class: "small muted" }, "Nichts offen.") : null]);
    return det;
  };
  main.append(h("div", { class: "col", style: { gap: "8px" } }, [...d.serien].sort((a, b) => ordnung(a) - ordnung(b)).map(karte)));
}
function thumbBoxMini(path) { const b = thumbBox(path, "headphones"); b.classList.add("np-mini"); return b; }

// ------------------------------------------------------------------ Serien: neue und fehlende Episoden
const sxe = e => `S${String(e.staffel).padStart(2, "0")}E${String(e.nr).padStart(2, "0")}`;
async function viewSerien(main) {
  const f = store.get("serien", { zeige: "aktuell" });
  const btn = h("button", { class: "btn", onclick: async () => {
    btn.disabled = true;
    try { const j = await api("POST", "/api/serien/pruefen"); warte(j.id); } catch (e) { toast(e.message, "err"); btn.disabled = false; }
  } }, icon("refresh"), "Jetzt suchen");
  const fort = h("span", { class: "small muted" });
  const warte = id => { viewTimer = setInterval(async () => {
    try { const j = await api("GET", "/api/jobs/" + id);
      if (["läuft", "wartet"].includes(j.status)) { fort.replaceChildren(h("span", { class: "spin" }), " Suche läuft …"); return; }
      clearInterval(viewTimer); if (j.status !== "fertig") toast(j.error || "Suche fehlgeschlagen", "err"); route(); } catch (e) { }
  }, 2500); };
  main.append(pageHead("Neue Episoden", "Vergleicht deine Serien täglich mit der Seriendatenbank TVmaze – unabhängig davon, auf welcher Plattform sie laufen. Zeigt nur an, lädt nichts herunter.", [icon("tv"), "Serien"], fort, btn));
  let d;
  try { d = await api("GET", "/api/serien"); } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  const laeuft = (await api("GET", "/api/jobs").catch(() => [])).find(j => j.kind === "serien" && ["läuft", "wartet"].includes(j.status));
  if (laeuft) { btn.disabled = true; warte(laeuft.id); }
  if (!d.stand) { main.append(h("div", { class: "card empty" }, laeuft ? h("span", {}, h("span", { class: "spin" }), " Die erste Suche läuft, das dauert bei vielen Serien einige Minuten …") : "Noch nicht gesucht. Die erste Suche startet kurz nach dem Start von allein.")); return; }
  const ign = ignorierFilter(d, "serien", e => sxe(e));
  const ruht = new Set(d.ruhend);
  const unsicher = s => !!(s.quelle && s.quelle.unsicher);          // automatisch geraten: zählt erst nach Bestätigung mit
  const aktiv = d.serien.filter(s => !ruht.has(s.pfad) && !unsicher(s));
  const pruefen = d.serien.filter(s => !ruht.has(s.pfad) && unsicher(s)).length;
  const sum = k => aktiv.reduce((n, s) => n + s[k].length, 0);
  const ohne = aktiv.filter(s => s.fehler).length;
  main.append(h("div", { class: "stats" },
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("angekuendigt")), h("div", { class: "l" }, "angekündigt")),
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("neu")), h("div", { class: "l" }, "neu erschienen")),
    h("div", { class: "stat" }, h("div", { class: "n" }, sum("fehlt")), h("div", { class: "l" }, "ältere fehlen")),
    h("div", { class: "stat" + (pruefen ? " warn" : "") }, h("div", { class: "n" }, pruefen), h("div", { class: "l" }, "Zuordnung prüfen")),
    h("div", { class: "stat" }, h("div", { class: "n" }, ohne), h("div", { class: "l" }, "nicht zugeordnet")),
    h("div", { class: "stat" }, h("div", { class: "n", style: { fontSize: "15px" } }, new Date(d.stand).toLocaleString(LOCALE, { dateStyle: "short", timeStyle: "short" })), h("div", { class: "l" }, `${d.serien.length} Serien · letzte Suche`))));
  const FILTER = { aktuell: ["Neu & angekündigt", s => !ruht.has(s.pfad) && !unsicher(s) && (s.angekuendigt.length || s.neu.length)], fehlt: ["Unvollständig", s => !ruht.has(s.pfad) && !unsicher(s) && s.fehlt.length],
    pruefen: [`${T("Zuordnung prüfen")} (${pruefen})`, s => !ruht.has(s.pfad) && unsicher(s)],
    offen: [`${T("Nicht zugeordnet")} (${ohne})`, s => !ruht.has(s.pfad) && s.fehler], ruhend: [`${T("Ruhend")} (${ruht.size})`, s => ruht.has(s.pfad)], alle: ["Alle", () => true] };
  main.append(h("div", { class: "row wrap", style: { marginBottom: "14px" } }, h("div", { class: "seg" }, Object.entries(FILTER).map(([k, [l]]) =>
    h("button", { class: f.zeige === k ? "on" : "", onclick: () => { f.zeige = k; store.set("serien", f); route(); } }, l)))));
  const merken = async (s, e, kuenftig) => {
    try {
      await api("POST", "/api/merkliste", { titel: `${s.name} ${sxe(e)}` + (e.titel && e.titel !== "TBA" ? ` – ${e.titel}` : ""), typ: "Serie", grund: kuenftig ? "Künftiges Release" : "Folge oder Teil fehlt", pfad: s.pfad, faellig: kuenftig ? e.datum : "" });
      toast("In der Merkliste eingetragen", "ok");
    } catch (x) { toast(x.message, "err"); }
  };
  const zeile = (s, e, k) => h("div", { class: "folge" }, h("span", { class: "mono muted", style: { width: "62px", flex: "none" } }, sxe(e)),
    h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, e.titel || "–"), h("div", { class: "small muted" }, e.datum ? (k === "angekuendigt" ? "erscheint " : "erschienen ") + datum(e.datum) : "Termin offen")),
    h("button", { class: "btn sm", onclick: () => merken(s, e, k === "angekuendigt") }, icon("bookmark"), "Merken"),
    h("button", { class: "btn sm ghost", title: "Erledigt oder nicht gewünscht: nicht mehr anzeigen", onclick: () => ign.setzen([ign.key(s, e)], true) }, icon("check"), "Ignorieren"));
  const lazy = (det, body, fn) => det.addEventListener("toggle", () => { if (det.open && !body.childNodes.length) body.append(...fn().flat().filter(Boolean)); });
  const alleIgn = es => h("button", { class: "btn sm ghost", onclick: ev => { ev.preventDefault(); ign.setzen(es(), true); } }, "Alle ignorieren");
  const block = (s, k, titel, cls) => { if (!s[k].length) return null;
    const body = h("div", { class: "box-body folgen" });
    const det = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), titel, h("span", { class: "badge " + cls }, s[k].length), h("span", { class: "spacer" }), alleIgn(() => s[k].map(e => ign.key(s, e)))), body);
    lazy(det, body, () => s[k].slice(0, 300).map(e => zeile(s, e, k)));
    return det; };
  // Ältere Lücken je Staffel: eine ganze fehlende Staffel ist eine Zeile statt zwanzig
  const fehlBlock = s => { if (!s.fehlt.length) return null;
    const je = new Map(); for (const e of s.fehlt) { if (!je.has(e.staffel)) je.set(e.staffel, []); je.get(e.staffel).push(e); }
    const body = h("div", { class: "box-body col", style: { gap: "8px" } });
    const det = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), "Ältere Episoden fehlen", h("span", { class: "badge warn" }, s.fehlt.length),
      h("span", { class: "small muted", style: { fontWeight: 400 } }, document.createTextNode(`${T("in")} ${je.size} ${T(je.size > 1 ? "Staffeln" : "Staffel")}`)), h("span", { class: "spacer" }), alleIgn(() => s.fehlt.map(e => ign.key(s, e)))), body);
    lazy(det, body, () => [...je].sort((a, b) => a[0] - b[0]).map(([st, es]) => { const b2 = h("div", { class: "box-body folgen" });
      const d2 = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), document.createTextNode(`${T("Staffel")} ${st}`), h("span", { class: "badge warn" }, es.length),
        s.staffeln.includes(st) ? null : h("span", { class: "badge" }, "ganze Staffel fehlt"), h("span", { class: "spacer" }), alleIgn(() => es.map(e => ign.key(s, e)))), b2);
      lazy(d2, b2, () => es.map(e => zeile(s, e, "fehlt")));
      return d2; }));
    return det; };
  const zuordnen = async s => {
    const q = h("input", { class: "inp", value: s.name.replace(/\s*\(\d{4}\)\s*$/, ""), placeholder: "Titel, am besten auf Englisch" });
    const liste = h("div", { class: "col", style: { marginTop: "12px" } });
    const suche = async () => {
      liste.replaceChildren(h("span", { class: "spin" }));
      try {
        const r = await api("GET", "/api/serien/suche?q=" + encodeURIComponent(q.value));
        liste.replaceChildren(...(r.length ? r.map(x => h("div", { class: "folge" },
          h("div", { class: "fi np-mini" + (x.bild ? " has-img" : "") }, x.bild ? h("img", { alt: "", src: x.bild }) : icon("tv")),
          h("div", { class: "grow" }, h("div", { class: "nm" }, x.name, x.jahr ? h("span", { class: "muted" }, ` (${x.jahr})`) : null), h("div", { class: "small muted" }, [x.sender, x.status].filter(Boolean).join(" · "))),
          h("button", { class: "btn sm primary", onclick: async () => {
            try { await api("POST", "/api/serien/zuordnung", { pfad: s.pfad, id: x.id }); $(".overlay")?.remove(); toast("Zugeordnet – wirkt bei der nächsten Suche", "ok"); } catch (e) { toast(e.message, "err"); }
          } }, "Das ist sie"))) : [h("div", { class: "muted" }, "Nichts gefunden. Versuche den englischen Originaltitel.")]));
      } catch (e) { liste.replaceChildren(h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message))); }
    };
    q.addEventListener("keydown", e => { if (e.key === "Enter") suche(); });
    modal({ title: "Serie zuordnen: " + s.name, wide: true, body: h("div", {}, h("div", { class: "row" }, q, h("button", { class: "btn", onclick: suche }, "Suchen")), liste) });
    suche();
  };
  const ordnung = s => -(s.neu.length * 1000 + s.angekuendigt.length * 100 + Math.min(s.fehlt.length, 99));
  const zeige = d.serien.filter(FILTER[f.zeige] ? FILTER[f.zeige][1] : () => true).sort((a, b) => ordnung(a) - ordnung(b) || a.name.localeCompare(b.name));
  if (!zeige.length) { main.append(h("div", { class: "card empty" }, "Keine Serien in dieser Ansicht.")); return; }
  const bestaetigen = async s => { try { await api("POST", "/api/serien/zuordnung", { pfad: s.pfad, id: s.quelle.id }); toast("Zuordnung bestätigt", "ok"); route(); } catch (e) { toast(e.message, "err"); } };
  const karte = s => {
    const u = unsicher(s), q = s.quelle, voll = !s.fehler && !u && !s.abweichend && !s.angekuendigt.length && !s.neu.length && !s.fehlt.length;
    const zahl = (k, cls, wort) => s[k].length && !u ? h("span", { class: "badge " + cls }, document.createTextNode(`${s[k].length} ${T(wort)}`)) : null;
    const body = h("div", { class: "box-body col", style: { gap: "10px" } });
    const det = h("details", { class: "box" }, h("summary", { class: "qsum" }, icon("chev", "chev"),
      h("div", { class: "fi np-mini" + (q && q.bild ? " has-img" : "") }, q && q.bild ? h("img", { loading: "lazy", alt: "", src: q.bild }) : icon("tv")),
      h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, document.createTextNode(s.name)),
        h("div", { class: "small muted", style: { fontWeight: 400 } }, document.createTextNode([s.gruppe, `${s.anzahl} ${T("Episoden")}, ${s.staffeln.length} ${T(s.staffeln.length > 1 ? "Staffeln" : "Staffel")}`,
          q ? `${q.name}${q.jahr ? " (" + q.jahr + ")" : ""}` : null, q && q.status].filter(Boolean).join(" · ")))),
      zahl("angekuendigt", "accent", "angekündigt"), zahl("neu", "ok", "neu"), zahl("fehlt", "warn", s.fehlt.length === 1 ? "fehlt" : "fehlen"),
      voll ? h("span", { class: "badge ok" }, icon("check"), "vollständig") : null,
      u ? h("span", { class: "badge warn" }, "Zuordnung prüfen") : null,
      s.abweichend && !u && s.abweichend.lokal >= s.abweichend.katalog && !s.neu.length && !s.angekuendigt.length ? h("span", { class: "badge ok", title: "nach der Gesamtzahl der Episoden" }, icon("check"), "vollständig") : null,
      s.abweichend && !u ? h("span", { class: "badge" }, "andere Zählung") : null,
      s.fehler ? h("span", { class: "badge warn" }, "nicht zugeordnet") : null), body);
    lazy(det, body, () => [
      u ? h("div", { class: "iss warn" }, icon("info"), h("span", {}, document.createTextNode(`${T("Automatisch zugeordnet zu")} „${q.name}${q.jahr ? " (" + q.jahr + ")" : ""}“${q.sender ? " · " + q.sender : ""}. ${T("Der Ordnername passt nicht eindeutig – bis zur Bestätigung zählt diese Serie nicht mit.")}`))) : null,
      h("div", { class: "row wrap" },
        u ? h("button", { class: "btn sm primary", onclick: () => bestaetigen(s) }, icon("check"), "Stimmt") : null,
        h("button", { class: "btn sm" + (u ? "" : " ghost"), onclick: () => zuordnen(s) }, u || s.fehler ? "Andere Serie wählen" : "Zuordnung ändern"),
        h("button", { class: "btn sm ghost", title: "Ruhende Serien zählen nicht mit", onclick: async () => { await api("POST", "/api/serien/ruhend", { pfad: s.pfad, an: !ruht.has(s.pfad) }); route(); } }, ruht.has(s.pfad) ? "Wieder beobachten" : "Ruhen lassen"),
        q && q.url ? h("a", { class: "btn sm ghost", href: q.url, target: "_blank", rel: "noopener" }, "Katalog") : null),
      s.fehler ? h("div", { class: "iss warn" }, icon("info"), h("span", {}, s.fehler)) : null,
      s.abweichend ? h("div", { class: "iss info" }, icon("info"), h("span", {}, document.createTextNode(`${T("Die Staffeln sind hier anders gezählt als im Katalog – ältere Lücken lassen sich nicht einzeln bestimmen.")} ${s.abweichend.lokal} ${T("Episoden vorhanden")}, ${s.abweichend.katalog} ${T("im Katalog")}.`))) : null,
      s.ign ? h("div", { class: "small muted" }, `${s.ign} ignoriert · `, h("a", { href: "#", onclick: ev => { ev.preventDefault(); ign.setzen(s.ignKeys, false); } }, "wieder anzeigen")) : null,
      block(s, "angekuendigt", "Angekündigt", "accent"), block(s, "neu", "Neu erschienen", "ok"), fehlBlock(s)]);
    return det;
  };
  main.append(h("div", { class: "col", style: { gap: "8px" } }, zeige.slice(0, 400).map(karte)));
  if (zeige.length > 400) main.append(h("div", { class: "small muted", style: { marginTop: "12px" } }, `${zeige.length - 400} weitere Serien – Filter nutzen.`));
}

// ------------------------------------------------------------------ Serien: Folgen aus den Downloads einsortieren
const sxeM = f => `S${String(f.staffel).padStart(2, "0")}` + f.episoden.map(e => "E" + String(e).padStart(2, "0")).join("");
const errCard = e => h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, document.createTextNode(e.message || String(e)))));
async function viewSerienEin(main) {
  main.append(pageHead("Serien einsortieren", "Folgen aus den Downloads in den Serienordner verschieben und dabei nach „Serie S01E02 Titel“ benennen.", [icon("tv"), "Serien"],
    h("button", { class: "btn", onclick: () => route() }, icon("refresh"), "Aktualisieren")));
  const lade = h("div", { class: "card row" }, h("span", { class: "spin" }), "Downloads werden gelesen …"); main.append(lade);
  let d;
  try { d = await api("GET", "/api/serien/quellen"); } catch (e) { lade.replaceWith(errCard(e)); return; }
  lade.remove();
  if (!d.bibliothek) main.append(h("div", { class: "card", style: { marginBottom: "16px" } }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, document.createTextNode(T("Serien-Bibliothek nicht gefunden:") + " " + S.config.kategorien.serien.lib)))));
  main.append(h("div", { class: "mono muted small", style: { marginBottom: "10px" } }, document.createTextNode(d.ordner.join("  ·  "))));
  if (!d.dateien.length) { main.append(h("div", { class: "card empty" }, "Keine Serienfolgen in den Downloads.", h("div", { class: "small muted", style: { marginTop: "6px" } }, "Erkannt werden Videodateien mit Folgennummer im Namen (S01E02 oder 1x02)."))); return; }
  const je = new Map(); for (const f of d.dateien) { const k = f.serie.toLowerCase(); if (!je.has(k)) je.set(k, []); je.get(k).push(f); }
  const kann = d.bibliothek && d.gruppen.length;
  const zeile = f => { const ref = ((f.bestand || [])[0] || {}).bild, fx = { ...f, vorschlag: { titel: `${f.serie} ${sxeM(f)}` } };
    return h("div", { class: "folge sfolge" },
      f.bild ? h("button", { class: "fi np-mini fthumb", title: "Reinschauen", onclick: () => reinschauen(fx) }, icon("tv"),
        h("img", { loading: "lazy", alt: "", src: standbild(f.pfad, f.bild.dauer * .2, 320), onload: ev => ev.target.parentNode.classList.add("has-img"), onerror: ev => ev.target.remove() })) : h("div", { class: "fi np-mini" }, icon("tv")),
      h("div", { class: "grow" },
        h("div", { class: "nm" }, h("span", { class: "mono muted" }, sxeM(f) + " "), txt(f.titel || "")),
        h("div", { class: "mono muted small ellipsis", title: f.name }, txt(f.name)),
        h("div", { class: "row wrap", style: { gap: "8px", marginTop: "8px" } }, h("span", { class: "badge" }, size(f.groesse)), bildBadges(f.bild, ref, d.min),
          f.bild && d.min && f.bild.stufe < d.min ? h("span", { class: "badge warn" }, icon("alert"), txt(T("unter der Mindestauflösung") + ` (${d.min}p)`)) : null,
          f.hinweise.map(t => h("span", { class: "badge warn" }, icon("alert"), t))),
        f.ziel ? h("div", { class: "small mono muted break", style: { marginTop: "6px" } }, txt("→ " + f.ziel)) : null,
        (f.bestand || []).map(v => { const u = urteil(f.bild, v.bild); return h("div", { class: "fvgl" },
          h("div", { class: "small" }, h("span", { class: "muted" }, "Schon vorhanden: "), h("span", { class: "mono" }, txt(v.name))),
          h("div", { class: "row wrap", style: { gap: "8px", marginTop: "6px" } }, v.groesse ? h("span", { class: "badge" }, size(v.groesse)) : null, bildBadges(v.bild, null, d.min), u ? h("span", { class: "badge " + u[0] }, u[1]) : null),
          h("div", { class: "row wrap", style: { gap: "8px", marginTop: "8px" } },
            h("button", { class: "btn sm", onclick: () => { S.ton = { ziel: v.pfad, quelle: f.pfad, paare: [], ohne: [] }; location.hash = "#/serien/tonspur"; } }, icon("music"), "Fassungen kombinieren"))); })),
      h("div", { class: "aktionen" }, h("button", { class: "btn primary", disabled: !kann, onclick: () => serienForm([f], d) }, icon("inbox"), "Einsortieren"),
        f.bild ? h("button", { class: "btn", onclick: () => reinschauen(fx) }, icon("image"), "Reinschauen") : null,
        h("button", { class: "btn danger", onclick: async () => { if (await downloadEntfernen(f.pfad, f.groesse, [])) route(); } }, icon("x"), "Löschen"))); };
  const gruppen = [...je.values()];
  main.append(h("div", { class: "col", style: { gap: "8px" } }, gruppen.map(fs => { const f0 = fs[0], da = fs.filter(f => (f.bestand || []).length).length;
    const body = h("div", { class: "box-body folgen" });
    const det = h("details", { class: "box" }, h("summary", { class: "qsum" }, icon("chev", "chev"), h("div", { class: "fi np-mini" }, icon("tv")),
      h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, txt(f0.serie || T("Serie nicht erkannt"))),
        h("div", { class: "small muted", style: { fontWeight: 400 } }, txt(`${fs.length} ${T(fs.length > 1 ? "Folgen" : "Folge")} · ${size(fs.reduce((n, f) => n + f.groesse, 0))}` + (f0.bekannt ? ` · ${f0.gruppe}` : "")))),
      f0.bekannt ? null : h("span", { class: "badge warn" }, "neue Serie"),
      da ? h("span", { class: "badge info" }, txt(`${da} ${T("schon vorhanden")}`)) : null,
      fs.length > 1 ? h("button", { class: "btn sm primary", disabled: !kann, onclick: ev => { ev.preventDefault(); serienForm(fs, d); } }, icon("inbox"), "Alle einsortieren") : null), body);
    det.addEventListener("toggle", () => { if (det.open && !body.childNodes.length) body.append(...fs.map(zeile)); });
    if (gruppen.length === 1) det.open = true;
    return det; })));
}

// Eine Folge (mit allen Angaben) oder alle Folgen einer Serie auf einmal einsortieren.
async function serienForm(liste, d) {
  const einzeln = liste.length === 1, f0 = liste[0], merk = store.get("serie", {});
  const hatAlt = liste.some(f => (f.bestand || []).length);
  const v = { gruppe: f0.gruppe || (d.gruppen.includes(merk.gruppe) ? merk.gruppe : d.gruppen[0]), serie: f0.serie, staffel: f0.staffel, episoden: f0.episoden.join(", "), titel: f0.titel,
    vorhandene: einzeln ? "behalten" : "auslassen", backup: true };
  const alt = f => (f.bestand || [])[0];
  const eintrag = f => ({ quelle: f.pfad, gruppe: v.gruppe, serie: v.serie, staffel: einzeln ? v.staffel : f.staffel,
    episoden: einzeln ? String(v.episoden).split(/\D+/).filter(Boolean).map(Number) : f.episoden, titel: einzeln ? v.titel : f.titel,
    ersetzt: v.vorhandene === "ersetzen" && alt(f) ? alt(f).pfad : "", backup: v.backup });
  const auswahl = () => liste.filter(f => !(v.vorhandene === "auslassen" && alt(f)));
  const zielBox = h("div", { class: "zielliste" }), ersatzBox = h("div", { class: "col" });
  let timer = null, lauf = 0;
  const pruefe = () => { clearTimeout(timer); timer = setTimeout(async () => { const n = ++lauf, zeilen = [];
    for (const f of auswahl()) {
      let r; try { r = await api("POST", "/api/serien/ziel", eintrag(f)); } catch (e) { r = { ok: false, ziel: "", fehler: e.message }; }
      if (n !== lauf) return;
      zeilen.push(h("div", { class: "ziel" }, icon(r.ok ? "target" : "alert"), h("span", { class: "mono break grow" }, txt(r.ziel || f.name)),
        r.neue_serie && r.ok ? h("span", { class: "badge warn" }, "neuer Serienordner") : null,
        r.fehler ? h("div", { class: "ziel-f" }, txt(T(r.fehler) + (alt(f) && r.fehler.startsWith("Diese Folge") ? " " + T("Unten lässt sich die vorhandene Fassung ersetzen.") : ""))) : null));
    }
    const aus = liste.length - auswahl().length;
    if (aus) zeilen.push(h("div", { class: "small muted" }, txt(`${aus} ${T("schon vorhandene bleiben in den Downloads.")}`)));
    zielBox.replaceChildren(...zeilen);
  }, 300); };
  const zeigeErsatz = () => {
    if (!hatAlt) return;
    const text = x => [x.name, x.groesse ? size(x.groesse) : "", x.bild ? `${x.bild.breite}×${x.bild.hoehe}` : ""].filter(Boolean).join(" · ");
    const ers = v.vorhandene === "ersetzen";
    ersatzBox.replaceChildren(...[
      h("label", { class: "f" }, einzeln ? "Vorhandene Fassung in der Bibliothek" : "Schon vorhandene Folgen", h("select", { class: "inp", onchange: e => { v.vorhandene = e.target.value; zeigeErsatz(); pruefe(); } },
        einzeln ? h("option", { value: "behalten", selected: !ers }, "behalten – den Download zusätzlich einsortieren") : h("option", { value: "auslassen", selected: !ers }, "auslassen – nur neue Folgen einsortieren"),
        h("option", { value: "ersetzen", selected: ers }, einzeln ? txt(T("ersetzen:") + " " + text(alt(f0))) : "ersetzen – die Downloads treten an ihre Stelle"))),
      ers ? h("div", { class: "iss warn" }, icon("alert"), h("span", {}, "Die vorhandene Fassung wird aus der Bibliothek genommen, sobald der Download vollständig dort liegt.")) : null,
      ers ? h("label", { class: "check" }, h("input", { type: "checkbox", checked: v.backup, onchange: e => { v.backup = e.target.checked; zeigeErsatz(); } }), "Alte Fassung im Backup behalten (Film-Downloads/_Backup/Ersetzt/Serien)") : null,
      ers && !v.backup ? h("div", { class: "iss err" }, icon("alert"), h("span", {}, "Ohne Backup wird die alte Fassung endgültig gelöscht.")) : null].filter(Boolean));
  };
  const inp = (k, props = {}) => h("input", { class: "inp", value: v[k], oninput: e => { v[k] = e.target.value; pruefe(); }, ...props });
  const grpSel = h("select", { class: "inp", onchange: e => { v.gruppe = e.target.value; pruefe(); } }, d.gruppen.map(k => h("option", { value: k, selected: k === v.gruppe }, txt(k))));
  const body = h("div", { class: "col" },
    h("div", { class: "mono muted small break" }, txt(einzeln ? f0.name : `${liste.length} ${T("Folgen")}`)),
    h("div", { class: "form-grid" },
      h("label", { class: "f s4" }, "Serie (Name des Ordners)", inp("serie")), h("label", { class: "f s2" }, "Gruppe", grpSel),
      einzeln ? h("label", { class: "f s1" }, "Staffel", inp("staffel", { inputMode: "numeric", maxLength: 2 })) : null,
      einzeln ? h("label", { class: "f s2" }, "Episode", inp("episoden", { inputMode: "numeric", placeholder: "4 oder 4, 5" })) : null,
      einzeln ? h("label", { class: "f s3" }, "Titel der Folge (optional)", inp("titel")) : null),
    zielBox, ersatzBox,
    h("div", { class: "small muted" }, "Jede Datei wird kopiert, geprüft und erst danach aus den Downloads entfernt. Eine vorhandene Fassung wird nur ersetzt, wenn du es oben auswählst."));
  zeigeErsatz(); pruefe();
  const ok = await modal({ title: einzeln ? "Folge einsortieren" : "Alle Folgen einsortieren", body, wide: true, actions: [{ label: "Abbrechen", value: false }, { label: "Einsortieren", kind: "primary", value: true }] });
  lauf++;
  if (!ok) return;
  try {
    const eintraege = auswahl().map(eintrag);
    if (!eintraege.length) { toast("Alle Folgen sind schon vorhanden – nichts einsortiert.", "err"); return; }
    for (const e of eintraege) { const r = await api("POST", "/api/serien/ziel", e); if (!r.ok) { toast(T(r.fehler) || "Ziel nicht möglich", "err"); return serienForm(liste, d); } }
    const ers = eintraege.filter(e => e.ersetzt);
    if (ers.length) {
      const sicher = await modal({ title: "Vorhandene Fassung ersetzen?", body: h("div", { class: "col" },
        h("div", { class: "small muted" }, "Wird ersetzt"), h("div", { class: "dliste" }, ers.map(e => h("div", {}, txt(e.ersetzt)))),
        h("div", { class: "iss " + (v.backup ? "warn" : "err") }, icon("alert"), h("span", {}, v.backup ? "Die alte Fassung wird ins Backup verschoben und verschwindet aus der Bibliothek." : "Die alte Fassung wird endgültig gelöscht. Das lässt sich nicht rückgängig machen."))),
        actions: [{ label: "Abbrechen", value: false }, { label: "Ersetzen", kind: "danger", value: true }] });
      if (!sicher) return;
    }
    store.set("serie", { gruppe: v.gruppe });
    const j = await api("POST", "/api/serien/einsortieren", { eintraege });
    const cons = h("div", { class: "console", style: { maxHeight: "50vh" } });
    modal({ title: T("Einsortieren") + ": " + v.serie, body: cons, wide: true }).then(() => route());
    streamJob(j.id, cons, info => { const er = (info.result && info.result.ergebnisse) || [], gut = er.filter(x => x.ok).length;
      const alles = info.status === "fertig" && gut === er.length;
      toast(alles ? (gut === 1 ? "Folge einsortiert" : `${gut} ${T("Folgen einsortiert")}`) : info.status === "fertig" ? `${gut} ${T("von")} ${er.length} ${T("einsortiert – Einzelheiten im Protokoll")}` : (info.error || "Fehlgeschlagen"), alles ? "ok" : "err"); });
  } catch (e) { toast(e.message, "err"); }
}

// ------------------------------------------------------------------ Filme und Serien: Namen und Struktur der Bibliothek prüfen (liest nur)
async function viewBestand(main, bereich) {
  const film = bereich === "filme";
  const box = h("div");
  main.append(pageHead("Bestand prüfen", film ? "Namen und Ordner der Film-Bibliothek prüfen: doppelte Filme, fehlendes Jahr, Reste. Liest nur, ändert nichts."
    : "Namen und Ordner der Serien-Bibliothek prüfen: doppelte Folgen, falsche Staffelordner, Dateien ohne Folgennummer. Liest nur, ändert nichts.", [icon(film ? "film" : "tv"), film ? "Filme" : "Serien"],
    film ? h("a", { class: "btn", href: "#/filme/struktur" }, icon("folder"), "Struktur umbauen") : null,
    h("button", { class: "btn", onclick: () => load(true) }, icon("refresh"), "Neu einlesen")), box);
  async function load(neu) {
    box.replaceChildren(h("div", { class: "card row" }, h("span", { class: "spin" }), "Bibliothek wird gelesen …"));
    let d;
    try { d = await api("GET", `/api/bestand?bereich=${bereich}&neu=${neu ? "true" : "false"}`); } catch (e) { box.replaceChildren(errCard(e)); return; }
    const summe = d.befunde.reduce((n, b) => n + b.anzahl, 0);
    const teile = [h("div", { class: "stats" },
      h("div", { class: "stat" }, h("div", { class: "n" }, d.einheiten), h("div", { class: "l" }, film ? "Filme" : "Serien")),
      film ? null : h("div", { class: "stat" }, h("div", { class: "n" }, d.dateien), h("div", { class: "l" }, "Videodateien")),
      h("div", { class: "stat " + (summe ? "warn" : "ok") }, h("div", { class: "n" }, summe), h("div", { class: "l" }, "Auffälligkeiten")),
      h("div", { class: "stat" }, h("div", { class: "n", style: { fontSize: "15px" } }, new Date(d.zeit).toLocaleString(LOCALE, { dateStyle: "short", timeStyle: "short" })), h("div", { class: "l" }, "eingelesen")))];
    if (!d.befunde.length) teile.push(h("div", { class: "card" }, h("div", { class: "iss ok" }, icon("check"), h("span", {}, "Nichts gefunden – Namen und Struktur sind einheitlich."))));
    const liste = h("div", { class: "col", style: { gap: "8px" } });
    for (const [art, titel] of d.arten) {
      const bs = d.befunde.filter(b => b.art === art); if (!bs.length) continue;
      const body = h("div", { class: "box-body col", style: { gap: "8px" } });
      const det = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), titel, h("span", { class: "badge warn" }, bs.reduce((n, b) => n + b.anzahl, 0)),
        bs.length > 1 ? h("span", { class: "small muted", style: { fontWeight: 400 } }, txt(`${T("in")} ${bs.length} ${T(film ? "Gruppen" : "Serien")}`)) : null), body);
      det.addEventListener("toggle", () => { if (det.open && !body.childNodes.length) body.append(h("div", { class: "small muted" }, bs[0].text), ...bs.slice(0, 300).map(b => { const b2 = h("div", { class: "box-body" });
        const d2 = h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), txt(b.kopf), b.gruppe ? h("span", { class: "small muted", style: { fontWeight: 400 } }, txt(b.gruppe)) : null, h("span", { class: "badge" }, b.anzahl)), b2);
        d2.addEventListener("toggle", () => { if (d2.open && !b2.childNodes.length) b2.append(h("div", { class: "dliste" }, b.dateien.map(x => h("div", {}, txt(x.replace(/\\/g, "/")))),
          b.anzahl > b.dateien.length ? h("div", { class: "muted" }, txt(`+ ${b.anzahl - b.dateien.length} ${T("weitere")}`)) : null)); });
        return d2; })); });
      liste.append(det);
    }
    teile.push(liste);
    box.replaceChildren(...teile.filter(Boolean));
  }
  load(false);
}

// ------------------------------------------------------------------ Hörbücher: Mindestbitrate und Covergröße
async function viewHq(main) {
  const btn = h("button", { class: "btn", onclick: async () => { btn.disabled = true; try { const j = await api("POST", "/api/hoerbuecher/qualitaet/einlesen"); warte(j.id); } catch (e) { toast(e.message, "err"); btn.disabled = false; } } }, icon("refresh"), "Neu einlesen");
  const fort = h("span", { class: "small muted" });
  const warte = id => { fort.replaceChildren(h("span", { class: "spin" }), " ", "Wird eingelesen …"); clearInterval(viewTimer); viewTimer = setInterval(async () => {
    try { const j = await api("GET", "/api/jobs/" + id); if (!["läuft", "wartet"].includes(j.status)) { clearInterval(viewTimer); if (j.status !== "fertig") toast(j.error || "Einlesen fehlgeschlagen", "err"); route(); } } catch (e) { }
  }, 2500); };
  main.append(pageHead("Qualität", "Hörbücher unter deiner Mindestbitrate oder mit zu kleinem Cover. Liest nur, an den Dateien ändert sich nichts.", [icon("headphones"), "Hörbücher"], fort, btn));
  const box = h("div"); main.append(box);
  const f = store.get("hq", { zeige: "alle" });
  const ignorieren = async (keys, an) => { try { await api("POST", "/api/ignoriert", { bereich: "qualitaet", schluessel: keys, an }); load(); } catch (e) { toast(e.message, "err"); } };
  const merken = async v => { try { await api("POST", "/api/merkliste", v); toast("In der Merkliste eingetragen", "ok"); } catch (e) { toast(e.message, "err"); } };
  async function load() {
    let d;
    try { d = await api("GET", "/api/hoerbuecher/qualitaet"); } catch (e) { box.replaceChildren(errCard(e)); return; }
    if (d.laeuft && !viewTimer) { btn.disabled = true; warte(d.laeuft); }
    const seg = (bereich, stufen, akt, einheit) => h("div", { class: "seg" }, stufen.map(st => h("button", { class: akt === st ? "on" : "", onclick: async () => {
      try { await api("POST", "/api/qualitaet", { bereich, min: st }); load(); } catch (e) { toast(e.message, "err"); } } }, st ? `${st} ${einheit}` : "aus")));
    const regel = h("div", { class: "card col" },
      h("div", { class: "f" }, "Mindestbitrate", h("div", {}, seg("hb_kbit", d.stufen_kbit, d.kbit, "kbit/s"))),
      h("div", { class: "f" }, "Mindestgröße des Covers (kürzere Kante)", h("div", {}, seg("hb_cover", d.stufen_cover, d.cover, "px"))));
    if (!d.zeit) { box.replaceChildren(regel, h("div", { class: "card empty", style: { marginTop: "16px" } }, d.laeuft ? "Die Bibliothek wird gerade eingelesen …" : "Noch nicht eingelesen. „Neu einlesen“ erfasst Bitrate und Cover aller Hörbücher – das dauert einige Minuten und läuft im Hintergrund.")); return; }
    const offen = d.alben.filter(a => !a.ignoriert), ign = d.alben.filter(a => a.ignoriert);
    const stats = h("div", { class: "stats", style: { marginTop: "16px" } },
      h("div", { class: "stat " + (offen.length ? "warn" : "ok") }, h("div", { class: "n" }, offen.length), h("div", { class: "l" }, "unter den Vorgaben")),
      h("div", { class: "stat" }, h("div", { class: "n" }, offen.filter(a => a.zu_duenn).length), h("div", { class: "l" }, "Bitrate zu niedrig")),
      h("div", { class: "stat" }, h("div", { class: "n" }, offen.filter(a => a.zu_klein).length), h("div", { class: "l" }, "Cover zu klein")),
      h("div", { class: "stat" }, h("div", { class: "n" }, d.ohne_cover), h("div", { class: "l" }, "ohne Cover")),
      h("div", { class: "stat" }, h("div", { class: "n", style: { fontSize: "15px" } }, new Date(d.zeit).toLocaleString(LOCALE, { dateStyle: "short", timeStyle: "short" })), h("div", { class: "l" }, txt(`${d.gesamt} ${T("Hörbücher · eingelesen")}`))));
    const such = h("input", { class: "inp", placeholder: "Titel filtern", style: { maxWidth: "320px" } });
    const zeilen = h("div", { class: "folgen" });
    const ART = { alle: ["Alle", () => true], bitrate: ["Bitrate", a => a.zu_duenn], cover: ["Cover", a => a.zu_klein] };
    const zeige = () => { const q = such.value.trim().toLowerCase();
      const treffer = offen.filter(ART[f.zeige] ? ART[f.zeige][1] : () => true).filter(a => !q || a.rel.toLowerCase().includes(q)).sort((x, y) => x.rel.localeCompare(y.rel, LOCALE));
      zeilen.replaceChildren(...(treffer.length ? treffer.slice(0, 300).map(a => { const kante = Math.min(...a.cover);
        const notiz = [a.zu_duenn ? `${a.kbit} kbit/s (${T("gewünscht mindestens")} ${d.kbit})` : "", a.zu_klein ? (kante ? `Cover ${a.cover[0]}×${a.cover[1]} (${T("gewünscht mindestens")} ${d.cover} px)` : T("kein Cover")) : ""].filter(Boolean).join(", ");
        return h("div", { class: "folge" }, thumbBoxMini(a.pfad),
          h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, txt(a.album)), a.autor ? h("div", { class: "small muted" }, txt(a.autor)) : null,
            h("div", { class: "row wrap", style: { gap: "6px", marginTop: "3px" } },
              a.kbit ? h("span", { class: "badge" + (a.zu_duenn ? " warn" : "") }, txt(`${a.kbit} kbit/s`)) : null,
              kante ? h("span", { class: "badge" + (a.zu_klein ? " warn" : "") }, txt(`Cover ${a.cover[0]}×${a.cover[1]}`)) : h("span", { class: "badge err" }, "kein Cover"),
              a.format ? h("span", { class: "badge" }, a.format.toUpperCase()) : null, h("span", { class: "small muted" }, txt(`${a.dateien} ${T(a.dateien === 1 ? "Datei" : "Dateien")}`)))),
          h("button", { class: "btn sm", onclick: () => merken({ titel: a.album + (a.autor ? ` – ${a.autor}` : ""), typ: "Hörbuch", grund: "Schlechte Qualität", notiz, pfad: a.pfad }) }, icon("bookmark"), "Merken"),
          h("button", { class: "btn sm ghost", title: "So gewollt: nicht mehr anzeigen", onclick: () => ignorieren(["hb|" + a.rel], true) }, icon("check"), "Ignorieren")); })
        : [h("div", { class: "muted", style: { padding: "10px 4px" } }, "Nichts in dieser Ansicht.")]),
        treffer.length > 300 ? h("div", { class: "small muted", style: { padding: "10px 4px" } }, `${treffer.length - 300} weitere – Filter nutzen.`) : ""); };
    such.addEventListener("input", zeige); zeige();
    const liste = !d.kbit && !d.cover ? h("div", { class: "card empty", style: { marginTop: "16px" } }, "Beide Regeln sind ausgeschaltet.")
      : !offen.length ? h("div", { class: "card", style: { marginTop: "16px" } }, h("div", { class: "iss ok" }, icon("check"), h("span", {}, "Alle Hörbücher erfüllen die Vorgaben.")))
      : h("div", { class: "card", style: { marginTop: "16px" } }, h("div", { class: "row wrap", style: { marginBottom: "10px" } },
          h("div", { class: "seg" }, Object.entries(ART).map(([k, [l]]) => h("button", { class: f.zeige === k ? "on" : "", onclick: () => { f.zeige = k; store.set("hq", f); load(); } }, l))), h("span", { class: "spacer" }), such), zeilen);
    box.replaceChildren(...[regel, stats, liste, ign.length ? h("div", { class: "small muted", style: { marginTop: "12px" } }, `${ign.length} ignoriert · `,
      h("a", { href: "#", onclick: ev => { ev.preventDefault(); ignorieren(ign.map(a => "hb|" + a.rel), false); } }, "wieder anzeigen")) : null].filter(Boolean));
  }
  load();
}

// ------------------------------------------------------------------ Filme: Struktur umbauen
async function viewUmbau(main) {
  main.append(pageHead("Struktur umbauen", "Die Film-Bibliothek zwischen „eine Datei je Film“ und „ein Ordner je Film“ umstellen und Namen vereinheitlichen. Es wird nur umbenannt – nichts kopiert, gelöscht oder überschrieben.", [icon("film"), "Filme"]));
  let kats = [];
  try { kats = (await api("GET", "/api/filme/quellen")).kategorien; } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  const v = store.get("umbau", { ziel: "ordner", vereinheitlichen: true, kategorien: [] });
  v.kategorien = v.kategorien.filter(k => kats.includes(k));
  const out = h("div", { style: { marginTop: "16px" } });
  const eigene = {};                        // in der Vorschau von Hand gesetzte Namen: Quellpfad -> Name
  const seg = h("div", { class: "seg" }, [["ordner", "Ein Ordner je Film"], ["flach", "Eine Datei je Film"]].map(([k, l]) =>
    h("button", { class: v.ziel === k ? "on" : "", "data-v": k, onclick: () => { v.ziel = k; store.set("umbau", v); seg.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.v === k)); bsp(); out.replaceChildren(); } }, l)));
  const beispiel = h("div", { class: "mono small muted", style: { marginTop: "8px" } });
  const bsp = () => { beispiel.textContent = v.ziel === "ordner" ? "Movies\\Metropolis (1927)\\Metropolis (1927).mp4" : "Movies\\Metropolis (1927).mp4"; };
  bsp();
  const vorschau = async () => {
    if (!v.kategorien.length) { toast("Bitte mindestens eine Kategorie wählen", "err"); return; }
    out.replaceChildren(h("div", { class: "card" }, h("span", { class: "spin" }), " Bibliothek wird gelesen …"));
    let p;
    try { p = await api("POST", "/api/umbau/plan", { ...v, namen: eigene }); } catch (e) { out.replaceChildren(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
    const pruefen = [...p.offen, ...p.filme.filter(f => f.hinweis && !f.hinweis.startsWith("mehrere"))];
    const anw = h("button", { class: "btn primary", disabled: !p.filme.length, onclick: async () => {
      const ok = await modal({ title: "Umstellung bestätigen", body: h("div", { class: "col" },
        h("p", { style: { margin: 0 } }, `${p.filme.length} Filme in ${v.kategorien.join(", ")} werden umbenannt bzw. verschoben.`),
        h("div", { class: "iss warn" }, icon("info"), h("span", {}, "Plex sieht umbenannte Dateien zunächst als neu. Damit Gesehen-Status und Sammlungen erhalten bleiben, vorher in Plex unter Einstellungen → Bibliothek „Papierkorb nach jedem Scan automatisch leeren“ ausschalten und nach dem Scan prüfen.")),
        h("div", { class: "small muted" }, "Der Lauf schreibt ein Protokoll und lässt sich darüber vollständig zurücknehmen.")),
        actions: [{ label: "Abbrechen", value: false }, { label: "Jetzt umstellen", kind: "primary", value: true }] });
      if (!ok) return;
      const senden = async trotz => {
        const j = await api("POST", "/api/umbau/anwenden", { ...v, namen: eigene, erwartet: p.filme.length, trotz_wiedergabe: trotz });
        const cons = h("div", { class: "console", style: { maxHeight: "50vh" } });
        modal({ title: "Umstellung läuft", body: cons, wide: true }).then(() => route());
        streamJob(j.id, cons, info => toast(info.status === "fertig" ? "Umstellung fertig" : (info.error || "Fehlgeschlagen"), info.status === "fertig" ? "ok" : "err"));
      };
      try { await senden(false); }
      catch (e) {
        if (e.status === 409 && e.detail && e.detail.grund === "wiedergabe") {
          const w = await modal({ title: "Wird gerade abgespielt", body: h("div", { class: "issues" }, e.detail.titel.map(t => h("div", { class: "iss warn" }, icon("play"), h("span", {}, t)))),
            actions: [{ label: "Abbrechen", value: false }, { label: "Trotzdem umstellen", kind: "danger", value: true }] });
          if (w) { try { await senden(true); } catch (e2) { toast(e2.message, "err"); } }
        } else toast(e.message, "err");
      }
    } }, icon("play"), `${p.filme.length} Filme umstellen`);
    out.replaceChildren(
      h("div", { class: "stats" },
        h("div", { class: "stat" }, h("div", { class: "n" }, p.filme.length), h("div", { class: "l" }, "werden umgestellt")),
        h("div", { class: "stat" }, h("div", { class: "n" }, p.passt), h("div", { class: "l" }, "passen schon")),
        h("div", { class: "stat" }, h("div", { class: "n" }, p.uebersprungen.length), h("div", { class: "l" }, "übersprungen")),
        h("div", { class: "stat" }, h("div", { class: "n" }, p.vorschlaege), h("div", { class: "l" }, "Namen neu gebildet")),
        h("div", { class: "stat" + (p.ohne_jahr ? " err" : "") }, h("div", { class: "n" }, p.ohne_jahr), h("div", { class: "l" }, "ohne Jahr – bitte eintragen"))),
      pruefen.length ? h("details", { class: "box", open: true }, h("summary", {}, icon("chev", "chev"), "Namen prüfen", h("span", { class: "badge warn" }, pruefen.length)),
        h("div", { class: "box-body" }, h("div", { class: "small muted", style: { marginBottom: "8px" } }, "Diese Namen waren nicht sauber. Vorschlag übernehmen oder ändern (Eingabetaste). Ohne Jahr erkennt Plex den Film schlechter."),
          pruefen.map(f => { const inp = h("input", { class: "inp", value: f.film, placeholder: "Titel (Jahr)" });
            const setze = () => { if (inp.value.trim() && inp.value.trim() !== f.film) { eigene[f.schluessel] = inp.value.trim(); vorschau(); } };
            inp.addEventListener("keydown", e => { if (e.key === "Enter") setze(); }); inp.addEventListener("blur", setze);
            return h("div", { class: "umzug" }, h("div", { class: "mono small muted break" }, f.schluessel), h("div", { class: "row", style: { marginTop: "5px" } }, inp, h("span", { class: "badge " + (f.hinweis.startsWith("Jahr") ? "err" : "warn") }, f.hinweis.startsWith("Jahr") ? "Jahr fehlt" : "Vorschlag"))); }))) : null,
      h("div", { class: "row", style: { marginBottom: "12px" } }, h("span", { class: "spacer" }), anw),
      p.uebersprungen.length ? h("details", { class: "box", open: true }, h("summary", {}, icon("chev", "chev"), "Übersprungen", h("span", { class: "badge warn" }, p.uebersprungen.length)),
        h("div", { class: "box-body" }, p.uebersprungen.slice(0, 300).map(u => h("div", { class: "umzug" }, h("div", { class: "mono break" }, u.pfad), h("div", { class: "small muted" }, u.grund))))) : null,
      p.filme.length ? h("details", { class: "box", open: true }, h("summary", {}, icon("chev", "chev"), "Vorschau", h("span", { class: "badge accent" }, p.filme.length)),
        h("div", { class: "box-body" }, p.filme.slice(0, 400).map(f => h("div", { class: "umzug" },
          f.zuege.map(([a, b]) => h("div", { class: "mono small break" }, h("span", { class: "muted" }, a), h("span", { class: "pfeil" }, " → "), b)),
          f.hinweis ? h("span", { class: "badge warn" }, f.hinweis) : null)),
          p.filme.length > 400 ? h("div", { class: "small muted", style: { marginTop: "8px" } }, `… und ${p.filme.length - 400} weitere`) : null)) : h("div", { class: "card empty" }, "Alles hat schon die gewählte Struktur."));
  };
  main.append(h("div", { class: "card" },
    h("div", { class: "f" }, "Zielstruktur", h("div", {}, seg), beispiel),
    h("div", { class: "f", style: { marginTop: "14px" } }, "Kategorien", h("div", { class: "row wrap" }, kats.map(k => h("label", { class: "check" },
      h("input", { type: "checkbox", checked: v.kategorien.includes(k), onchange: e => { v.kategorien = e.target.checked ? [...v.kategorien, k] : v.kategorien.filter(x => x !== k); store.set("umbau", v); out.replaceChildren(); } }), k)))),
    h("label", { class: "check", style: { marginTop: "14px" } }, h("input", { type: "checkbox", checked: v.vereinheitlichen, onchange: e => { v.vereinheitlichen = e.target.checked; store.set("umbau", v); out.replaceChildren(); } }),
      "Namen vereinheitlichen: „Titel (Jahr)“, z. B. Metropolis(1927) → Metropolis (1927)"),
    h("div", { class: "row", style: { marginTop: "14px" } }, h("span", { class: "spacer" }), h("button", { class: "btn", onclick: vorschau }, icon("target"), "Vorschau"))), out);

  // Plex-Abgleich und frühere Läufe
  const plexBox = h("div", {});
  const plexBtn = h("button", { class: "btn", onclick: async () => {
    plexBox.replaceChildren(h("span", { class: "spin" }), " Plex wird abgefragt …");
    try {
      const r = await api("GET", "/api/umbau/plex");
      const liste = (titel, cls, arr, f) => arr.length ? h("details", { class: "box" }, h("summary", {}, icon("chev", "chev"), titel, h("span", { class: "badge " + cls }, arr.length)),
        h("div", { class: "box-body" }, arr.map(x => h("div", { class: "umzug mono small break" }, f(x))))) : null;
      plexBox.replaceChildren(h("div", { class: "iss " + (r.fehlt.length || r.unerkannt.length ? "warn" : "ok") }, icon(r.fehlt.length || r.unerkannt.length ? "info" : "check"),
        h("span", {}, `Plex kennt ${r.in_plex} von ${r.dateien} Filmdateien.`)),
        liste("Von Plex nicht gefunden", "err", r.fehlt, x => x), liste("In Plex ohne Zuordnung", "warn", r.unerkannt, x => x),
        liste("Jahr weicht ab", "warn", r.jahr, x => `${x.datei}  ·  Plex: ${x.plex}`));
    } catch (e) { plexBox.replaceChildren(h("div", { class: "iss warn" }, icon("info"), h("span", {}, e.message))); }
  } }, icon("shield"), "Mit Plex abgleichen");
  main.append(h("div", { class: "card", style: { marginTop: "16px" } }, h("h2", {}, icon("shield"), "Hat Plex alles übernommen?"),
    h("p", { class: "muted", style: { marginTop: 0 } }, "Nach einer Umstellung in Plex die Bibliothek scannen lassen, dann hier abgleichen: jede Filmdatei muss in Plex auftauchen und einem Film zugeordnet sein."),
    h("div", { class: "row" }, plexBtn), h("div", { style: { marginTop: "12px" } }, plexBox)));
  const logs = await api("GET", "/api/umbau/protokolle").catch(() => []);
  if (logs.length) main.append(h("div", { class: "card pad-0", style: { marginTop: "16px" } }, h("table", { class: "t" }, h("tr", {}, h("th", {}, "Frühere Läufe"), h("th", {}, "Ziel"), h("th", {}, "Umbenennungen"), h("th", {}, "")),
    logs.map(l => h("tr", {}, h("td", {}, new Date(l.zeit).toLocaleString(LOCALE), h("div", { class: "small muted" }, l.kategorien.join(", "))), h("td", {}, l.ziel === "ordner" ? "Ordner je Film" : "Datei je Film"), h("td", {}, l.zuege),
      h("td", { style: { textAlign: "right" } }, l.zurueckgenommen ? h("span", { class: "badge" }, "zurückgenommen") : h("button", { class: "btn sm", onclick: async () => {
        const ok = await modal({ title: "Lauf zurücknehmen", body: h("p", { style: { margin: 0 } }, `Alle ${l.zuege} Umbenennungen dieses Laufs werden rückgängig gemacht.`), actions: [{ label: "Abbrechen", value: false }, { label: "Zurücknehmen", kind: "danger", value: true }] });
        if (!ok) return;
        try {
          const j = await api("POST", "/api/umbau/zurueck", { name: l.name });
          const cons = h("div", { class: "console", style: { maxHeight: "50vh" } });
          modal({ title: "Rücknahme läuft", body: cons, wide: true }).then(() => route());
          streamJob(j.id, cons, info => toast(info.status === "fertig" ? "Zurückgenommen" : (info.error || "Fehlgeschlagen"), info.status === "fertig" ? "ok" : "err"));
        } catch (e) { toast(e.message, "err"); }
      } }, "Zurücknehmen")))))));
}

// ------------------------------------------------------------------ Filme einsortieren
// Bildangaben einer Videodatei als Marken, auf Wunsch im Vergleich zu einer zweiten Fassung
const CODEC = { h264: "H.264", hevc: "H.265", av1: "AV1", mpeg4: "MPEG-4", mpeg2video: "MPEG-2", vp9: "VP9", vc1: "VC-1", aac: "AAC", ac3: "AC3", eac3: "E-AC3", dts: "DTS", mp3: "MP3", truehd: "TrueHD", opus: "Opus", flac: "FLAC" };
const KAN = { 1: "Mono", 2: "Stereo", 6: "5.1", 8: "7.1" };
const codec = c => CODEC[c] || (c || "").toUpperCase();
const mbit = k => k >= 1000 ? (k / 1000).toFixed(1).replace(".", ",") + " Mbit/s" : k + " kbit/s";
const txt = s => document.createTextNode(s);
// Vergleich je Kriterium: 1 = Download besser, -1 = schlechter, 2 = weicht ab (ohne Wertung), 0 = gleich oder nicht vergleichbar
const vgl = (x, y, tol = .05) => !x || !y ? 0 : x > y * (1 + tol) ? 1 : x < y * (1 - tol) ? -1 : 0;
const tonWert = b => [Math.max(0, ...b.ton.map(t => t.kanaele)), b.ton.length, b.ton.filter(t => t.sprache).length];
const kriterien = (n, a) => { if (!n || !a) return {}; const tn = tonWert(n), ta = tonWert(a);
  return { bild: vgl(n.breite * n.hoehe, a.breite * a.hoehe), dauer: Math.abs(n.dauer - a.dauer) >= 2 ? 2 : 0, rate: n.video === a.video ? vgl(n.kbit, a.kbit) : 0,
    ton: Math.sign(tn[0] - ta[0]) || Math.sign(tn[1] - ta[1]) || Math.sign(tn[2] - ta[2]) }; };
const MARKE = { 1: ["ok", "↑ ", "besser als die vorhandene Fassung"], [-1]: ["warn", "↓ ", "schlechter als die vorhandene Fassung"], 2: ["info", "≠ ", "weicht von der vorhandenen Fassung ab"] };
const bildBadges = (b, ref, min = 0) => { if (!b) return [];
  const k = kriterien(b, ref);
  const bd = (wert, inhalt, sonst = "", tip = "", ic = null) => { const m = MARKE[wert]; return h("span", { class: "badge " + (m ? m[0] : sonst), title: m ? m[2] : tip }, ic, txt((m ? m[1] : "") + inhalt)); };
  return [
    bd(k.bild, `${b.breite}×${b.hoehe}`, !ref && min && b.stufe < min ? "warn" : "", b.stufe + "p"),
    b.dauer ? bd(k.dauer, hms(b.dauer)) : null,
    bd(k.rate, [codec(b.video), b.kbit ? mbit(b.kbit) : ""].filter(Boolean).join(" · ")),
    b.ton.length ? bd(k.ton, b.ton.map(t => [t.sprache.toUpperCase(), codec(t.codec), KAN[t.kanaele] || ""].filter(Boolean).join(" ")).join(", "), "", "", icon("music")) : null]; };
const urteil = (neu, alt) => {                        // nur was sich sicher sagen lässt: Stufe, bei gleichem Codec die Bitrate
  if (!neu || !alt) return null;
  if (neu.stufe !== alt.stufe) return neu.stufe > alt.stufe ? ["ok", "Download hat die höhere Auflösung"] : ["warn", "Download hat die niedrigere Auflösung"];
  if (neu.video === alt.video && neu.kbit && alt.kbit && Math.abs(neu.kbit - alt.kbit) > alt.kbit * .15)
    return neu.kbit > alt.kbit ? ["ok", "gleiche Auflösung, Download mit höherer Bitrate"] : ["warn", "gleiche Auflösung, Download mit niedrigerer Bitrate"];
  return ["", "etwa gleichwertig"];
};

async function viewFilme(main) {
  main.append(pageHead("Filme einsortieren", "Aus den Downloads in die Bibliothek verschieben, dabei nach „Titel (Jahr)“ benennen.", [icon("film"), "Filme"],
    h("button", { class: "btn", onclick: () => route() }, icon("refresh"), "Aktualisieren")));
  let d;
  try { d = await api("GET", "/api/filme/quellen"); } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  if (!d.vorhanden) {
    const tun = async aktion => { try { await api("POST", "/api/filme/ordner", { aktion }); S.config = await api("GET", "/api/config"); toast(aktion === "umbenennen" ? "Ordner umbenannt" : "Ordner angelegt", "ok"); route(); } catch (e) { toast(e.message, "err"); } };
    main.append(h("div", { class: "card col" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, "Ordner nicht gefunden: " + d.ordner)),
      d.aehnlich ? h("div", { class: "iss warn" }, icon("info"), h("span", {}, document.createTextNode(T("Daneben liegt ein fast gleich benannter Ordner:") + ` „${d.aehnlich}“` + (d.aehnlich !== d.aehnlich.trim() ? " " + T("(mit Leerzeichen am Ende)") : "")))) : null,
      h("div", { class: "row wrap" },
        d.aehnlich ? h("button", { class: "btn primary", onclick: () => tun("umbenennen") }, icon("check"), document.createTextNode(T("Umbenennen in") + ` „${base(d.ordner)}“`)) : null,
        h("button", { class: "btn" + (d.aehnlich ? "" : " primary"), onclick: () => tun("anlegen") }, icon("plus"), "Ordner anlegen"),
        h("a", { class: "btn", href: "#/einstellungen" }, icon("folder"), "Anderen Ordner wählen"))));
    return;
  }
  if (!d.kategorien.length) main.append(h("div", { class: "card", style: { marginBottom: "16px" } }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, "Film-Bibliothek nicht gefunden: " + S.config.kategorien.filme.lib))));
  main.append(h("div", { class: "mono muted small", style: { marginBottom: "10px" } }, d.ordner));
  if (!d.dateien.length) { main.append(h("div", { class: "card empty" }, "Keine Filme in den Downloads.")); return; }
  if (d.dateien.some(f => (f.bestand || []).some(v => v.bild) && f.bild)) main.append(h("div", { class: "muted small", style: { marginBottom: "10px" } }, "↑ besser, ↓ schlechter, ≠ abweichend – jeweils der Download gegenüber der vorhandenen Fassung."));
  main.append(h("div", { class: "col" }, d.dateien.map(f => h("div", { class: "card merk" },
    f.bild ? h("button", { class: "fi np-mini fthumb", title: "Reinschauen", onclick: () => reinschauen(f) }, icon("film"),
      h("img", { loading: "lazy", alt: "", src: standbild(f.pfad, f.bild.dauer * .2, 320), onload: ev => ev.target.parentNode.classList.add("has-img"), onerror: ev => ev.target.remove() }))
      : h("div", { class: "fi np-mini" }, icon("film")),
    h("div", { class: "grow", style: { minWidth: 0 } },
      h("div", { class: "np-title", style: { fontSize: "15px", marginTop: 0 } }, f.vorschlag.titel || f.name, f.vorschlag.jahr ? h("span", { class: "muted" }, ` (${f.vorschlag.jahr})`) : null),
      h("div", { class: "mono muted small ellipsis", title: f.name }, f.name),
      h("div", { class: "row wrap", style: { gap: "8px", marginTop: "8px" } }, h("span", { class: "badge" }, size(f.groesse)),
        f.bild ? bildBadges(f.bild, ((f.bestand || [])[0] || {}).bild, d.min) : (f.vorschlag.aufloesung ? h("span", { class: "badge" }, f.vorschlag.aufloesung) : null),
        f.bild && d.min && f.bild.stufe < d.min ? h("span", { class: "badge warn" }, icon("alert"), txt(T("unter der Mindestauflösung") + ` (${d.min}p)`)) : null,
        f.beiwerk.length ? h("span", { class: "badge" }, f.beiwerk.length + " Untertitel") : null,
        f.vorschlag.hinweise.map(t => h("span", { class: "badge warn" }, icon("alert"), t))),
      (f.bestand || []).map(v => { const u = urteil(f.bild, v.bild); return h("div", { class: "fvgl" },
        h("div", { class: "small" }, h("span", { class: "muted" }, "Schon vorhanden: "), h("span", { class: "mono" }, txt(v.name))),
        h("div", { class: "row wrap", style: { gap: "8px", marginTop: "6px" } }, v.groesse ? h("span", { class: "badge" }, size(v.groesse)) : null, bildBadges(v.bild, null, d.min),
          u ? h("span", { class: "badge " + u[0] }, u[1]) : null),
        h("div", { class: "row wrap", style: { gap: "8px", marginTop: "8px" } },
          h("button", { class: "btn sm", onclick: () => { S.ton = { ziel: v.pfad, quelle: f.pfad, paare: [], ohne: [] }; location.hash = "#/filme/tonspur"; } }, icon("music"), "Fassungen kombinieren"))); }),
      (f.bemerkungen || []).map(m => h("div", { class: "iss warn", style: { marginTop: "8px" } }, icon("alert"),
        h("span", {}, h("b", {}, m.grund), txt((m.notiz ? " – " + m.notiz.split("\n")[0] : "") + (m.titel ? ` (${m.titel})` : "")), " ", h("a", { href: "#/merkliste" }, "Merkliste"))))),
    h("div", { class: "aktionen" }, h("button", { class: "btn primary", disabled: !d.kategorien.length, onclick: () => filmForm(f, d) }, icon("inbox"), "Einsortieren"),
      f.bild ? h("button", { class: "btn", onclick: () => reinschauen(f) }, icon("image"), "Reinschauen") : null,
      h("button", { class: "btn danger", onclick: async () => { if (await downloadEntfernen(f.pfad, f.groesse, f.beiwerk)) route(); } }, icon("x"), "Löschen"))))));
}

const standbild = (pfad, sek, breite = 0) => `/api/filme/standbild?pfad=${encodeURIComponent(pfad)}&t=${(+sek).toFixed(2)}&b=${breite}`;

// Standbilder über den Film verteilt; gibt es schon eine Fassung in der Bibliothek, steht sie zum Vergleich daneben.
// Mit versatz (Sekunden, vorhandene minus neue Fassung) wird in beiden dieselbe Stelle gezeigt statt desselben Anteils der Laufzeit.
function reinschauen(f, versatz = null) {
  const alt = (f.bestand || []).filter(v => v.bild);
  const spalten = [{ kopf: "Download", pfad: f.pfad, bild: f.bild, neu: true }, ...alt.map(v => ({ kopf: "Vorhanden", pfad: v.pfad, bild: v.bild, name: v.name }))];
  const zeit = (sp, anteil) => versatz == null || !alt.length ? sp.bild.dauer * anteil : Math.max(0, alt[0].bild.dauer * anteil - (sp.neu ? versatz : 0));
  const bildEl = (sp, anteil) => { const sek = zeit(sp, anteil);
    return h("a", { class: "frame", href: standbild(sp.pfad, sek), target: "_blank", rel: "noopener", title: "In voller Auflösung öffnen" },
      h("img", { loading: "lazy", alt: "", src: standbild(sp.pfad, sek, 640), onerror: ev => ev.target.replaceWith(h("span", { class: "muted small" }, "Kein Bild")) }),
      h("span", { class: "frame-t" }, document.createTextNode(hms(sek)))); };
  const stellen = [.1, .25, .4, .55, .7, .85];
  const einzeln = spalten.length === 1;
  modal({ title: f.vorschlag.titel || f.name, wide: true, body: h("div", { class: "col" },
    h("div", { class: "muted small" }, "Ein Klick öffnet das Bild in voller Auflösung – erst dort lässt sich die Schärfe beurteilen."),
    einzeln ? null : h("div", { class: "frames", style: { "--n": spalten.length } }, spalten.map(sp => h("div", { class: "small" }, h("b", {}, sp.kopf),
      document.createTextNode(` · ${sp.bild.breite}×${sp.bild.hoehe}` + (sp.name ? ` · ${sp.name}` : ""))))),
    h("div", { class: "frames" + (einzeln ? " einzeln" : ""), style: { "--n": spalten.length } }, stellen.map(a => spalten.map(sp => bildEl(sp, a))))),
    actions: [{ label: "Schließen", value: null }] });
}

// Eine Videodatei endgültig aus den Downloads löschen – nur nach Rückfrage.
async function downloadEntfernen(pfad, groesse, beiwerk = []) {
  const ok = await modal({ title: "Aus den Downloads löschen", body: h("div", { class: "col" },
    h("div", { class: "mono break" }, document.createTextNode(pfad)),
    beiwerk.map(b => h("div", { class: "mono small muted break" }, document.createTextNode("+ " + base(b)))),
    h("div", { class: "iss warn" }, icon("alert"), h("span", {}, document.createTextNode(T("Die Datei wird endgültig gelöscht. Das lässt sich nicht rückgängig machen.") + (groesse ? ` (${size(groesse)})` : ""))))),
    actions: [{ label: "Abbrechen", value: false }, { label: "Endgültig löschen", kind: "danger", value: true }] });
  if (!ok) return false;
  try { await api("POST", "/api/downloads/entfernen", { pfad, beiwerk }); toast("Aus den Downloads gelöscht", "ok"); return true; }
  catch (e) { toast(e.message, "err"); return false; }
}

// ------------------------------------------------------------------ Tonspur aus einer zweiten Fassung übernehmen
const SPRACHEN = [["", "keine Angabe"], ["deu", "Deutsch"], ["eng", "Englisch"], ["fra", "Französisch"], ["spa", "Spanisch"], ["ita", "Italienisch"], ["jpn", "Japanisch"], ["kor", "Koreanisch"],
  ["tur", "Türkisch"], ["rus", "Russisch"], ["pol", "Polnisch"], ["nld", "Niederländisch"], ["por", "Portugiesisch"], ["swe", "Schwedisch"], ["dan", "Dänisch"]];
const spracheRaten = (ton, name) => { const t = (ton.sprache || "").toLowerCase(); if (t) return t === "ger" ? "deu" : t === "fre" ? "fra" : t;
  const n = name.toLowerCase(); return /english|\beng\b|\.en\./.test(n) ? "eng" : /german|deutsch|\bger\b/.test(n) ? "deu" : /french|\bfra\b/.test(n) ? "fra" : ""; };

async function tonWahl(titel, start) {
  let gewaehlt = null;
  const box = h("div", { class: "col" });
  const laden = async pfad => {
    let d;
    try { d = await api("GET", "/api/tonspur/liste?pfad=" + encodeURIComponent(pfad || "")); } catch (e) { if (pfad) return laden(""); toast(e.message, "err"); return; }
    const nimm = p => { gewaehlt = p; $(".overlay .modal-f .btn.primary")?.click(); };
    box.replaceChildren(...[
      d.pfad ? h("div", { class: "row wrap" }, h("span", { class: "mono small break grow" }, document.createTextNode(d.pfad)),
        h("button", { class: "btn sm", onclick: () => nimm(d.pfad) }, icon("check"), "Diesen Ordner wählen")) : h("div", { class: "muted small" }, "Einen Bereich wählen, dann eine Datei oder – für eine ganze Staffel – einen Ordner."),
      h("div", { class: "list" }, [
        d.pfad ? h("div", { class: "item wide", onclick: () => laden(d.eltern) }, h("div", { class: "fi" }, icon("back")), h("div", { class: "nm muted" }, "Eine Ebene höher")) : null,
        d.ordner.map(o => h("div", { class: "item wide", onclick: () => laden(o.pfad) }, h("div", { class: "fi" }, icon("folder")), h("div", { class: "nm ellipsis grow" }, document.createTextNode(o.name)))),
        d.dateien.map(o => h("div", { class: "item wide", onclick: () => nimm(o.pfad) }, h("div", { class: "fi" }, icon("film")),
          h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm ellipsis" }, document.createTextNode(o.name)), h("div", { class: "small muted" }, size(o.groesse))))),
        d.pfad && !d.ordner.length && !d.dateien.length ? h("div", { class: "empty" }, "Hier liegen keine Ordner und keine Videodateien.") : null].flat().filter(Boolean))].filter(Boolean));
  };
  laden(start || "");
  const r = await modal({ title: titel, body: box, wide: true, actions: [{ label: "Abbrechen", value: false }, { label: "Übernehmen", kind: "primary", value: true }] });
  return r && gewaehlt ? gewaehlt : null;
}

function viewTon(main, bereich) {
  const t = S.ton = S.ton || { ziel: "", quelle: "", paare: [], ohne: [] };
  main.append(pageHead("Fassungen kombinieren", "Aus zwei Fassungen desselben Schnitts eine Datei machen: das bessere Bild behalten und die Tonspuren beider oder nur einer Fassung. Nichts wird neu kodiert, die bisherige Datei geht ins Backup.",
    [icon(bereich === "serien" ? "tv" : "film"), bereich === "serien" ? "Serien" : "Filme"]));
  const out = h("div", { class: "col", style: { marginTop: "16px" } });
  const wahl = (k, titel, start) => { const inp = h("input", { class: "inp mono", readOnly: true, value: t[k], placeholder: "noch nichts gewählt" });
    return h("label", { class: "f" }, titel, h("div", { class: "row" }, inp,
      h("button", { class: "btn", onclick: async e => { e.preventDefault(); const p = await tonWahl(titel, t[k] ? t[k].replace(/[\\/][^\\/]*$/, "") : start); if (p) { t[k] = p; inp.value = p; t.paare = []; t.ohne = []; zeige(); } } }, icon("folder"), "Wählen"))); };
  const pruefBtn = h("button", { class: "btn primary", onclick: () => pruefe(null) }, icon("play"), "Prüfen");
  main.append(h("div", { class: "card col" },
    wahl("ziel", "Vorhandene Fassung in der Bibliothek", S.config.kategorien[bereich].lib),
    wahl("quelle", "Zweite Fassung (andere Sprache oder besseres Bild)", S.config.film_downloads),
    h("div", { class: "row wrap" }, h("span", { class: "muted small grow" }, bereich === "serien" ? "Für eine ganze Staffel zwei Ordner wählen – zugeordnet wird über die Folgennummer (S01E02)." : "Zwei Dateien wählen. Geprüft wird über die Szenenwechsel, ob beide gleich geschnitten sind."), pruefBtn)), out);

  const laufe = (job, titel, fertig) => { const cons = h("div", { class: "console", style: { maxHeight: "220px" } });
    const stop = h("button", { class: "btn sm", onclick: () => api("POST", `/api/jobs/${job.id}/stop`).catch(() => { }) }, "Abbrechen");
    out.replaceChildren(h("div", { class: "card" }, h("div", { class: "row", style: { marginBottom: "10px" } }, h("span", { class: "spin" }), h("b", {}, titel), h("span", { class: "spacer" }), stop), cons,
      h("div", { class: "muted small", style: { marginTop: "8px" } }, "Läuft auf dem Server weiter, auch wenn dieses Fenster geschlossen wird – das Ergebnis steht dann unter „Aufgaben“.")));
    streamJob(job.id, cons, info => { pruefBtn.disabled = false; fertig(info); }); };

  async function pruefe(paar) {                          // paar gesetzt: Tiefenprüfung nur für dieses Paar
    if (!paar && !(t.ziel && t.quelle)) return toast("Bitte beide Fassungen wählen.", "err");
    pruefBtn.disabled = true;
    try {
      const j = await api("POST", "/api/tonspur/pruefen", paar ? { ziel: paar.ziel, quelle: paar.quelle, tief: true } : { ziel: t.ziel, quelle: t.quelle });
      laufe(j, paar ? "Tiefenprüfung läuft – der ganze Film wird durchgesehen …" : "Prüfung läuft …", info => {
        const r = info.result;
        if (!r) { out.replaceChildren(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, info.error || "Abgebrochen")))); if (paar) setTimeout(zeige, 2500); return; }
        if (paar) { const i = t.paare.findIndex(x => x.ziel === paar.ziel && x.quelle === paar.quelle); if (i >= 0) t.paare[i] = r.paare[0]; } else { t.paare = r.paare; t.ohne = r.ohne; }
        zeige();
      });
    } catch (e) { toast(e.message, "err"); pruefBtn.disabled = false; }
  }

  async function fuegeHinzu(liste) {
    const unsinn = liste.find(x => (x.wahl.bild === "alt" && x.wahl.ton === "alt") || (x.wahl.bild === "neu" && x.wahl.ton === "neu"));
    if (unsinn) return toast(unsinn.wahl.bild === "alt" ? "Bild und Ton der vorhandenen Fassung – das ist die Datei, die schon da ist." : "Bild und Ton nur von der neuen Fassung – dafür unter „Einsortieren“ die vorhandene Fassung ersetzen.", "err");
    const wasText = x => `${T("Bild")}: ${T(x.wahl.bild === "alt" ? "vorhandene Fassung" : "neue Fassung")} · ${T("Ton")}: ${T({ beide: "beide Fassungen", alt: "nur vorhandene Fassung", neu: "nur neue Fassung" }[x.wahl.ton])}`;
    const ok = await modal({ title: "Fassungen kombinieren", body: h("div", { class: "col" },
      liste.map(x => h("div", {}, h("div", { class: "mono small break" }, document.createTextNode(base(x.ziel))), h("div", { class: "small muted" }, document.createTextNode(wasText(x) + (x.versatz ? ` · ${T("Versatz")} ${x.versatz > 0 ? "+" : ""}${x.versatz} s` : ""))))),
      h("div", { class: "iss" }, icon("info"), h("span", {}, "Es entsteht eine neue Datei in der Bibliothek. Die bisherige Fassung wird ins Backup verschoben, nichts wird gelöscht. Je Film dauert das etwa so lange wie zweimal Kopieren."))),
      actions: [{ label: "Abbrechen", value: false }, { label: "Kombinieren", kind: "primary", value: true }] });
    if (!ok) return;
    try {
      const j = await api("POST", "/api/tonspur/hinzufuegen", { eintraege: liste.map(x => ({ ziel: x.ziel, quelle: x.quelle, versatz: x.versatz, ...x.wahl })) });
      laufe(j, "Die neue Datei wird geschrieben …", info => {
        for (const e of (info.result || {}).ergebnisse || []) { const x = t.paare.find(y => y.quelle === e.quelle); if (x) x.fertig = e; }
        if (!info.result) toast(info.error || "Abgebrochen", "err");
        zeige();
      });
    } catch (e) { toast(e.message, "err"); }
  }

  const URTEIL = { identisch: ["ok", "identisch geschnitten"], versatz: ["ok", "gleicher Schnitt"], unklar: ["warn", "nicht eindeutig – Tiefenprüfung nötig"], tempo: ["err", "anderes Tempo – nicht möglich"],
    schnitt: ["err", "anders geschnitten – nicht möglich"], verschieden: ["err", "keine Übereinstimmung"], unmoeglich: ["err", "nicht möglich"], fehler: ["err", "Fehler bei der Prüfung"] };
  const geht = x => ["identisch", "versatz"].includes(x.urteil) && !x.fertig;
  const tonText = b => b.ton.map(s => [s.sprache.toUpperCase(), (s.codec || "").toUpperCase(), s.kanaele ? s.kanaele + " Kanäle" : ""].filter(Boolean).join(" ")).join(", ") || "kein Ton";

  function zeige() {
    if (!t.paare.length) { out.replaceChildren(); return; }
    const alle = t.paare.filter(geht);
    out.replaceChildren(...[
      t.paare.length > 1 ? h("div", { class: "row wrap" }, h("b", {}, document.createTextNode(`${t.paare.length} ${T("Paare")}`)), h("span", { class: "spacer" }),
        alle.length ? h("button", { class: "btn primary", onclick: () => fuegeHinzu(alle) }, icon("music"), document.createTextNode(`${T("Alle möglichen kombinieren")} (${alle.length})`)) : null) : null,
      ...t.paare.map(x => {
        const u = URTEIL[x.urteil] || URTEIL.fehler;
        if (x.b && !x.wahl) x.wahl = { spur: 0, sprache: spracheRaten(x.b.ton[0] || {}, x.quelle), sprache_alt: "", titel: "", bild: "alt", ton: "beide" };
        const ohneSprache = x.a && x.a.ton.some(s => !s.sprache);
        const sel = (wert, opts, set) => h("select", { class: "inp", onchange: e => set(e.target.value) }, opts.map(([v, l]) => h("option", { value: v, selected: String(wert) === String(v) }, l)));
        const sprachen = w => SPRACHEN.some(o => o[0] === w) ? SPRACHEN : [...SPRACHEN, [w, w.toUpperCase()]];
        const schau = { pfad: x.quelle, name: base(x.quelle), vorschlag: { titel: base(x.ziel) }, bild: x.b, bestand: x.a ? [{ pfad: x.ziel, name: base(x.ziel), bild: x.a }] : [] };
        return h("div", { class: "card col" },
          h("div", { class: "row wrap" }, h("div", { class: "grow", style: { minWidth: 0 } },
            h("div", { class: "np-title", style: { fontSize: "15px", marginTop: 0 } }, document.createTextNode(base(x.ziel))),
            h("div", { class: "mono muted small break" }, document.createTextNode("+ " + base(x.quelle)))),
            h("span", { class: "badge " + u[0] }, u[1])),
          x.a && x.b ? h("div", { class: "row wrap", style: { gap: "8px" } },
            h("span", { class: "badge" }, document.createTextNode(`${T("Vorhanden")}: ${hms(x.a.dauer)} · ${x.a.fps} fps · ${tonText(x.a)}`)),
            h("span", { class: "badge" }, document.createTextNode(`${T("Neu")}: ${hms(x.b.dauer)} · ${x.b.fps} fps · ${tonText(x.b)}`)),
            x.schnitte ? h("span", { class: "badge" }, document.createTextNode(`${x.schnitte.gleich} ${T("von")} ${x.schnitte.verglichen} ${T("Schnitten deckungsgleich")}`)) : null,
            x.versatz ? h("span", { class: "badge info" }, document.createTextNode(`${T("Versatz")} ${x.versatz > 0 ? "+" : ""}${x.versatz} s`)) : null) : null,
          (x.gruende || []).map(g => h("div", { class: "iss " + (geht(x) || x.fertig ? "" : x.urteil === "unklar" ? "warn" : "err") }, icon(geht(x) ? "info" : "alert"), h("span", {}, document.createTextNode(g)))),
          x.fertig ? (x.fertig.ok
            ? h("div", { class: "col" }, h("div", { class: "iss ok" }, icon("check"), h("span", {}, document.createTextNode(`${T("Neue Datei geschrieben")} – ${x.fertig.bild || ""}, ${x.fertig.tonspuren} ${T("Tonspuren")}. ${T("Backup der bisherigen Fassung")}: ${x.fertig.backup}`))),
                x.entfernt ? h("div", { class: "muted small" }, "Die Download-Datei wurde entfernt.")
                  : h("div", { class: "row wrap" }, h("span", { class: "muted small grow" }, "Die zweite Fassung liegt noch in den Downloads."),
                      h("button", { class: "btn danger", onclick: async () => { if (await downloadEntfernen(x.quelle, 0)) { x.entfernt = true; zeige(); } } }, icon("x"), "Aus den Downloads entfernen")))
            : h("div", { class: "iss err" }, icon("alert"), h("span", {}, document.createTextNode(x.fertig.fehler + " – " + T("die vorhandene Fassung ist unverändert.")))))
          : h("div", { class: "col" },
            geht(x) ? h("div", { class: "form-grid" },
              h("label", { class: "f s3" }, "Bild behalten von", sel(x.wahl.bild, [["alt", `${T("vorhandene Fassung")} (${x.a.breite}×${x.a.hoehe})`], ["neu", `${T("neue Fassung")} (${x.b.breite}×${x.b.hoehe})`]], v => { x.wahl.bild = v; })),
              h("label", { class: "f s3" }, "Tonspuren", sel(x.wahl.ton, [["beide", "beide Fassungen"], ["alt", "nur vorhandene Fassung"], ["neu", "nur neue Fassung"]], v => { x.wahl.ton = v; })),
              x.b.ton.length > 1 ? h("label", { class: "f s2" }, "Tonspur der neuen Fassung", sel(x.wahl.spur, x.b.ton.map(s => [s.nr, `${s.nr + 1}: ${[s.sprache.toUpperCase(), s.codec.toUpperCase(), s.kanaele + " Kanäle", s.titel].filter(Boolean).join(" ")}`]), v => { x.wahl.spur = +v; })) : null,
              h("label", { class: "f s2" }, "Sprache der neuen Tonspur", sel(x.wahl.sprache, sprachen(x.wahl.sprache), v => { x.wahl.sprache = v; })),
              ohneSprache ? h("label", { class: "f s2" }, "Sprache der vorhandenen Spur (fehlt bisher)", sel(x.wahl.sprache_alt, SPRACHEN, v => { x.wahl.sprache_alt = v; })) : null) : null,
            h("div", { class: "row wrap" }, h("span", { class: "spacer" }),
              x.a && x.b ? h("button", { class: "btn", onclick: () => reinschauen(schau, x.versatz || 0) }, icon("image"), "Bilder vergleichen") : null,
              x.urteil === "unklar" ? h("button", { class: "btn primary", onclick: () => pruefe(x) }, icon("play"), "Tiefenprüfung") : null,
              geht(x) ? h("button", { class: "btn primary", onclick: () => fuegeHinzu([x]) }, icon("music"), "Kombinieren") : null)));
      }),
      t.ohne.length ? h("div", { class: "card" }, h("div", { class: "muted small" }, document.createTextNode(`${t.ohne.length} ${T("Dateien ohne passende Folge in der Bibliothek")}: ` + t.ohne.map(base).join(", ")))) : null].filter(Boolean));
  }
  zeige();
}

async function filmForm(f, d) {
  const merk = store.get("film", { kategorie: "" });
  const alt = f.bestand || [];
  const v = { quelle: f.pfad, beiwerk: f.beiwerk, titel: f.vorschlag.titel, jahr: f.vorschlag.jahr, zusatz: "", ersetzt: "", backup: true,
    kategorie: d.kategorien.includes(merk.kategorie) ? merk.kategorie : d.kategorien[0],
    schlecht: f.vorschlag.hinweise.length > 0, notiz: f.vorschlag.hinweise.join(", ") };
  if (alt.length && d.kategorien.includes(alt[0].name.split("/")[0])) v.kategorie = alt[0].name.split("/")[0];      // gleicher Film: gleiche Kategorie vorschlagen
  const zielBox = h("div", { class: "ziel" }), ersatzBox = h("div", { class: "col" });
  let timer = null;
  const pruefe = () => { clearTimeout(timer); timer = setTimeout(async () => {
    try {
      const r = await api("POST", "/api/filme/ziel", v);
      zielBox.replaceChildren(...[icon(r.ok ? "target" : "alert"), h("span", { class: "mono break grow" }, document.createTextNode(r.ziel || "")),
        r.fehler ? h("div", { class: "ziel-f" }, r.fehler, alt.length ? " " + T("Unten lässt sich die vorhandene Fassung ersetzen.") : "") : null].filter(Boolean));
    } catch (e) { }
  }, 250); };
  const katSel = h("select", { class: "inp", onchange: e => { v.kategorie = e.target.value; pruefe(); } }, d.kategorien.map(k => h("option", { value: k, selected: k === v.kategorie }, k)));
  const zeigeErsatz = () => {
    if (!alt.length) return;
    const gew = alt.find(x => x.pfad === v.ersetzt);
    const text = x => [x.name, x.groesse ? size(x.groesse) : "", x.bild ? `${x.bild.breite}×${x.bild.hoehe}` : ""].filter(Boolean).join(" · ");
    ersatzBox.replaceChildren(...[
      h("label", { class: "f" }, "Vorhandene Fassung in der Bibliothek", h("select", { class: "inp", onchange: e => { v.ersetzt = e.target.value; zeigeErsatz(); pruefe(); } },
        h("option", { value: "", selected: !v.ersetzt }, "behalten – den Download zusätzlich einsortieren"),
        alt.map(x => h("option", { value: x.pfad, selected: v.ersetzt === x.pfad }, document.createTextNode(T("ersetzen:") + " " + text(x)))))),
      gew ? h("div", { class: "iss warn" }, icon("alert"), h("span", {}, document.createTextNode(T("Die vorhandene Fassung wird aus der Bibliothek genommen, sobald der Download vollständig dort liegt:") + " " + gew.name))) : null,
      gew ? h("label", { class: "check" }, h("input", { type: "checkbox", checked: v.backup, onchange: e => { v.backup = e.target.checked; zeigeErsatz(); } }), "Alte Fassung im Backup behalten (Film-Downloads/_Backup/Ersetzt)") : null,
      gew && !v.backup ? h("div", { class: "iss err" }, icon("alert"), h("span", {}, "Ohne Backup wird die alte Fassung endgültig gelöscht.")) : null].filter(Boolean));
  };
  const inp = (k, props = {}) => h("input", { class: "inp", value: v[k], oninput: e => { v[k] = e.target.value; pruefe(); }, ...props });
  const notiz = h("input", { class: "inp", value: v.notiz, placeholder: "z. B. nur 720p, Ton aus dem Kino", oninput: e => { v.notiz = e.target.value; } });
  const body = h("div", { class: "col" },
    h("div", { class: "mono muted small break" }, f.name),
    h("div", { class: "form-grid" },
      h("label", { class: "f s4" }, "Filmtitel", inp("titel")), h("label", { class: "f s2" }, "Jahr", inp("jahr", { inputMode: "numeric", maxLength: 4, placeholder: "JJJJ" })),
      h("label", { class: "f s3" }, "Kategorie", katSel),
      h("label", { class: "f s3" }, "Zusatz (optional)", inp("zusatz", { placeholder: "z. B. Director's Cut" }))),
    zielBox, ersatzBox,
    h("label", { class: "check" }, h("input", { type: "checkbox", checked: v.schlecht, onchange: e => { v.schlecht = e.target.checked; } }), "Qualität noch schlecht – auf die Merkliste setzen"),
    h("label", { class: "f" }, "Notiz zur Qualität", notiz),
    h("div", { class: "small muted" }, "Die Datei wird kopiert, geprüft und erst danach aus den Downloads entfernt. Eine vorhandene Fassung wird nur ersetzt, wenn du es oben auswählst."));
  zeigeErsatz(); pruefe();
  const ok = await modal({ title: "Film einsortieren", body, wide: true, actions: [{ label: "Abbrechen", value: false }, { label: "Einsortieren", kind: "primary", value: true }] });
  if (!ok) return;
  try {
    const r = await api("POST", "/api/filme/ziel", v);
    if (!r.ok) { toast(r.fehler || "Ziel nicht möglich", "err"); return filmForm(f, d); }
    if (v.ersetzt) {
      const sicher = await modal({ title: "Vorhandene Fassung ersetzen?", body: h("div", { class: "col" },
        h("div", { class: "small muted" }, "Wird ersetzt"), h("div", { class: "mono break" }, document.createTextNode(v.ersetzt)),
        h("div", { class: "small muted" }, "durch"), h("div", { class: "mono break" }, document.createTextNode(f.name)),
        h("div", { class: "iss " + (v.backup ? "warn" : "err") }, icon("alert"), h("span", {}, v.backup ? "Die alte Fassung wird ins Backup verschoben und verschwindet aus der Bibliothek." : "Die alte Fassung wird endgültig gelöscht. Das lässt sich nicht rückgängig machen."))),
        actions: [{ label: "Abbrechen", value: false }, { label: "Ersetzen", kind: "danger", value: true }] });
      if (!sicher) return;
    }
    store.set("film", { kategorie: v.kategorie });
    const j = await api("POST", "/api/filme/verschieben", v);
    const cons = h("div", { class: "console", style: { maxHeight: "50vh" } });
    modal({ title: (v.ersetzt ? T("Ersetzen") : T("Verschieben")) + ": " + r.name, body: cons, wide: true }).then(() => route());
    streamJob(j.id, cons, info => { toast(info.status === "fertig" ? (v.ersetzt ? "Film ersetzt" : "Film einsortiert") : (info.error || "Fehlgeschlagen"), info.status === "fertig" ? "ok" : "err"); });
  } catch (e) { toast(e.message, "err"); }
}

// ------------------------------------------------------------------ Plex: läuft gerade
const ms = s => { s = Math.round(s || 0); const m = Math.floor(s / 60); return s >= 3600 ? hms(s) : `${m}:${String(s % 60).padStart(2, "0")}`; };
function plexCover(s, cls = "np-cover") {
  const box = h("div", { class: "fi " + cls }, icon(s.typ === "Film" ? "film" : s.typ === "Serie" ? "tv" : "headphones"));
  if (s.bild) {
    const img = h("img", { alt: "", src: "/api/plex/bild?pfad=" + encodeURIComponent(s.bild),
      onload: () => { if (img.naturalWidth) box.classList.add("has-img"); else img.remove(); }, onerror: () => img.remove() });
    box.prepend(img);
  }
  return box;
}
const trackText = s => { const nr = s.nr != null && s.nr !== "" ? (typeof s.nr === "number" ? "Track " + s.nr : s.nr) : null;
  return [nr, s.kopf && s.titel !== nr ? s.titel : null].filter(Boolean).join(" · "); };
function sessionCard(s, onReport) {
  const pct = s.dauer ? Math.min(100, s.stelle / s.dauer * 100) : 0;
  return h("div", { class: "card np" }, plexCover(s),
    h("div", { class: "np-body" },
      h("div", { class: "row wrap", style: { gap: "8px" } },
        h("span", { class: "badge " + (s.status === "läuft" ? "ok" : "warn") }, icon(s.status === "läuft" ? "play" : "pause"), s.status || "?"),
        h("span", { class: "badge" }, s.typ), s.benutzer ? h("span", { class: "small muted" }, s.benutzer) : null),
      h("div", { class: "np-title" }, s.kopf || s.titel),
      h("div", { class: "np-sub" }, trackText(s)),
      h("div", { class: "bar", style: { marginTop: "10px" } }, h("i", { style: { width: pct + "%" } })),
      h("div", { class: "row small muted", style: { marginTop: "5px" } }, h("span", { class: "mono" }, ms(s.stelle)), h("span", { class: "spacer" }), h("span", { class: "ellipsis" }, s.geraet), h("span", { class: "spacer" }), h("span", { class: "mono" }, ms(s.dauer))),
      onReport ? h("div", { class: "row", style: { marginTop: "12px" } }, h("button", { class: "btn primary", onclick: () => onReport(s) }, icon("flag"), "Problem melden")) : null));
}

async function reportSession(s, kopfzeile = "Problem melden") {
  const stelle = s.stelle;                      // Stelle im Moment des Tippens; im Verlauf gibt es keine
  let info;
  try { info = await api("GET", "/api/merkliste"); } catch (e) { toast(e.message, "err"); return; }
  const gruende = info.gruende.filter(g => g !== "Künftiges Release");
  let grund = gruende[0];
  const seg = h("div", { class: "gruende" }, gruende.map(g => h("button", { class: "btn" + (g === grund ? " on" : ""), "data-g": g, onclick: () => {
    grund = g; seg.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.g === g)); } }, g)));
  const notiz = h("textarea", { class: "inp", rows: 3, placeholder: "Was ist aufgefallen? (optional)" });
  const body = h("div", { class: "col" },
    h("div", { class: "row" }, plexCover(s, "np-mini"), h("div", {}, h("b", {}, s.kopf || s.titel), h("div", { class: "small muted" }, [trackText(s), stelle != null ? "Stelle " + ms(stelle) : null].filter(Boolean).join(" · ")))),
    h("div", { class: "f" }, "Was stimmt nicht?", seg), h("label", { class: "f" }, "Notiz", notiz));
  const ok = await modal({ title: kopfzeile, body, actions: [{ label: "Abbrechen", value: false }, { label: "In die Merkliste", kind: "primary", value: true }] });
  if (!ok) return;
  try {
    await api("POST", "/api/merkliste", { titel: s.kopf || s.titel, typ: s.typ, grund, notiz: notiz.value, pfad: s.ordner, datei: s.datei,
      track: trackText(s), stelle, dauer: s.dauer, geraet: s.geraet, benutzer: s.benutzer });
    toast("In der Merkliste eingetragen", "ok");
  } catch (e) { toast(e.message, "err"); }
}

async function homePlex(box) {
  box.style.marginTop = "16px";
  const kopf = (...r) => h("div", { class: "row", style: { marginBottom: "8px" } }, h("b", {}, "Läuft gerade"), h("span", { class: "spacer" }), ...r);
  let sig = null;
  const load = async () => {
    try {
      const st = await api("GET", "/api/plex/status");
      if (!st.verbunden) {
        if (sig === "aus") return; sig = "aus";
        box.replaceChildren(h("div", { class: "card row wrap" }, icon("play"), h("div", { class: "grow" }, h("b", {}, "Läuft gerade"),
          h("div", { class: "small muted" }, "Mit Plex gekoppelt zeigt die Übersicht, was gerade abgespielt wird.")), h("a", { class: "btn", href: "#/plex" }, "Plex koppeln")));
        return;
      }
      const ss = await api("GET", "/api/plex/wiedergaben");
      const neu = JSON.stringify(ss.map(s => [s.pfad || s.titel, s.kopf, s.zustand, s.benutzer]));
      if (neu === sig && !ss.length) return;
      sig = neu;
      box.replaceChildren(kopf(h("a", { href: "#/plex", class: "small" }, ss.length > 2 ? `alle ${ss.length} anzeigen` : "Details")),
        ss.length ? h("div", { class: "grid cols-2" }, ss.slice(0, 2).map(s => sessionCard(s, reportSession)))
          : h("div", { class: "card small muted" }, "Im Moment wird nichts abgespielt."));
    } catch (e) { }
  };
  const hier = location.hash;
  await load();
  if (location.hash === hier && !viewTimer) viewTimer = setInterval(() => { if (!$(".overlay")) load(); }, 10000);
}

// ------------------------------------------------------------------ Downloads im Überblick
async function viewDownloads(main) {
  main.append(pageHead("Downloads", "Was in den Downloads liegt, was davon schon in der Bibliothek ist und was sich einpflegen lässt. Die Übersicht selbst ändert nichts.", null,
    h("button", { class: "btn", onclick: () => route() }, icon("refresh"), "Aktualisieren")));
  const box = h("div", {}, h("div", { class: "card row" }, h("span", { class: "spin" }), "Downloads werden gelesen …")); main.append(box);
  let d;
  try { d = await api("GET", "/api/downloads"); } catch (e) { box.replaceChildren(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  const f = store.get("dl", { nur: true });
  const analysieren = e => { S.plan = null; S.imp.quelle = e.pfad; S.imp.step = "quelle"; saveImp(); location.hash = "#/hoerbuecher/einpflegen"; startPlan(); };
  const ART = { hoerbuch: ["headphones", "Hörbuch"], film: ["film", "Film"], backup: ["shield", "Backup"], sonst: ["folder", "Sonstiges"] };
  const zeile = e => {
    const [ic, art] = ART[e.art];
    const teile = [e.audio ? `${e.audio} Audiodateien` : null, e.video ? `${e.video} Videos` : null, e.sonst ? `${e.sonst} sonstige` : null].filter(Boolean);
    return h("div", { class: "folge" }, e.ordner ? Object.assign(thumbBox(e.pfad, ic), { className: "fi np-mini" }) : h("div", { class: "fi np-mini" }, icon(ic)),
      h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, document.createTextNode(e.name)),
        h("div", { class: "row wrap", style: { gap: "6px", marginTop: "3px" } }, h("span", { class: "badge" }, art), h("span", { class: "badge" }, size(e.groesse)),
          teile.length ? h("span", { class: "small muted" }, document.createTextNode(teile.map(t => T(t)).join(" · "))) : null,
          e.film && e.film.vorschlag.hinweise.map(t => h("span", { class: "badge warn" }, t)),
          e.bibliothek ? h("span", { class: "badge info", title: e.bibliothek }, T("schon vorhanden: ") + e.bibliothek) : (e.art === "hoerbuch" || e.art === "film" ? h("span", { class: "badge ok" }, "neu") : null))),
      e.art === "hoerbuch" ? h("button", { class: "btn sm primary", onclick: () => analysieren(e) }, icon("shield"), "Prüfen") : null,
      e.art === "film" ? h("button", { class: "btn sm primary", disabled: !d.kategorien.length, onclick: () => filmForm(e.film, d) }, icon("inbox"), "Einsortieren") : null);
  };
  const render = () => {
    const gruppen = d.gruppen.map(g => ({ ...g, zeige: g.eintraege.filter(e => !f.nur || e.art === "hoerbuch" || e.art === "film") })).filter(g => g.zeige.length);
    box.replaceChildren(...[
      d.hinweise.length ? h("div", { class: "card", style: { marginBottom: "16px" } }, d.hinweise.map(t => h("div", { class: "iss warn" }, icon("info"), h("span", {}, document.createTextNode(t))))) : null,
      h("div", { class: "row wrap", style: { marginBottom: "14px" } }, h("div", { class: "seg" },
        [[true, "Nur Hörbücher und Filme"], [false, "Alles"]].map(([v, l]) => h("button", { class: f.nur === v ? "on" : "", onclick: () => { f.nur = v; store.set("dl", f); render(); } }, l))),
        h("span", { class: "small muted mono" }, d.wurzeln.join(", "))),
      gruppen.length ? h("div", { class: "col", style: { gap: "16px" } }, gruppen.map(g => h("div", { class: "card" },
        h("h2", {}, icon("folder"), document.createTextNode(g.name || T("Direkt in den Downloads")), h("span", { class: "badge" }, g.zeige.length)),
        h("div", { class: "folgen" }, g.zeige.map(zeile))))) : h("div", { class: "card empty" }, "Nichts zum Einpflegen gefunden."),
    ].filter(Boolean));
  };
  render();
}

// ------------------------------------------------------------------ Plex: zuletzt gespielt
const BEREICHE = [["hoerbuecher", "Hörbücher", "headphones"], ["filme", "Filme", "film"], ["serien", "Serien", "tv"], ["musik", "Musik", "music"]];
function wann(t) {
  const d = new Date(t * 1000), tage = Math.round((new Date(new Date().toDateString()) - new Date(d.toDateString())) / 864e5);
  return (tage === 0 ? T("heute") : tage === 1 ? T("gestern") : d.toLocaleDateString(LOCALE)) + ", " + d.toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" });
}
function plexFehler(e) {
  return h("div", { class: "card" }, h("div", { class: "iss warn" }, icon("info"), h("span", {}, e.message + " ", h("a", { href: "#/plex" }, "Zu Plex"))));
}
async function viewVerlauf(main) {
  main.append(pageHead("Zuletzt gespielt", "Die zuletzt gespielten Titel je Bereich von deinem Plex-Server, auch angefangene Filme und Folgen. Fällt dir im Nachhinein etwas auf, lässt es sich hier anmerken.", [icon("play"), "Plex"],
    h("button", { class: "btn", onclick: () => route() }, icon("refresh"), "Aktualisieren")));
  let d;
  try { d = await api("GET", "/api/plex/verlauf"); } catch (e) { main.append(plexFehler(e)); return; }
  const f = store.get("verlauf", { zeige: "alle" });
  main.append(h("div", { class: "row", style: { marginBottom: "14px" } }, h("div", { class: "seg" }, [["alle", "Alle"], ...BEREICHE].map(([k, l]) =>
    h("button", { class: f.zeige === k ? "on" : "", onclick: () => { f.zeige = k; store.set("verlauf", f); route(); } }, l)))));
  const anmerken = async s => {
    const p = s.key ? await api("GET", "/api/plex/datei?key=" + encodeURIComponent(s.key)).catch(() => ({})) : {};
    reportSession({ ...s, stelle: s.offen ? s.stelle : null, datei: p.datei || "", ordner: p.ordner || "" }, "Anmerken");
  };
  const unter = s => s.typ === "Film" ? s.titel : s.typ === "Serie" ? [s.nr, s.titel].filter(Boolean).join(" · ")
    : [T("zuletzt") + " " + (trackText(s) || s.titel), s.anzahl > 1 ? `${s.anzahl} ${T("Titel gehört")}` : null].filter(Boolean).join(" · ");
  const zeile = s => h("div", { class: "folge" }, plexCover(s, "np-mini"),
    h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, s.kopf || s.titel),
      h("div", { class: "small", style: { color: "var(--text-2)" } }, document.createTextNode(unter(s))),
      h("div", { class: "small muted" }, s.offen ? h("span", { class: "badge info", style: { marginRight: "6px" } }, document.createTextNode(`${T("angefangen")} · ${hms(s.stelle)} ${T("von")} ${hms(s.dauer)}`)) : null,
        document.createTextNode([wann(s.wann), s.benutzer].filter(Boolean).join(" · ")))),
    h("button", { class: "btn sm", onclick: () => anmerken(s) }, icon("flag"), "Anmerken"));
  const KURZ = 3;                                   // in der Gesamtansicht zuerst nur die letzten drei je Bereich
  main.append(h("div", { class: "col", style: { gap: "16px" } }, BEREICHE.filter(([k]) => f.zeige === "alle" || f.zeige === k).map(([k, name, ic]) => {
    const alle = d[k] || [], liste = h("div", { class: "folgen" }), fuss = h("div", {});
    const zeige = offen => {
      liste.replaceChildren(...alle.slice(0, offen ? alle.length : KURZ).map(zeile));
      fuss.replaceChildren(alle.length > KURZ ? h("button", { class: "btn sm ghost", style: { marginTop: "8px" }, onclick: () => zeige(!offen) },
        icon("chev", offen ? "auf" : "ab"), offen ? "Weniger" : `${alle.length - KURZ} weitere anzeigen`) : "");
    };
    zeige(f.zeige !== "alle");
    return h("div", { class: "card" }, h("h2", {}, icon(ic), name), alle.length ? [liste, fuss] : h("div", { class: "muted small" }, "Noch nichts im Verlauf."));
  })));
}

// ------------------------------------------------------------------ Mindestauflösung für Filme und Serien
const pLabel = s => s >= 2160 ? "4K" : s + "p";
async function viewQual(main, bereich) {
  const film = bereich === "filme";
  const neuBtn = h("button", { class: "btn", onclick: () => load(true) }, icon("refresh"), "Neu einlesen");
  main.append(pageHead("Auflösung", film ? "Filme, deren beste vorhandene Fassung unter deiner Mindestauflösung liegt. Die Angaben kommen aus Plex, an den Dateien ändert sich nichts."
    : "Episoden, deren beste vorhandene Fassung unter deiner Mindestauflösung liegt. Die Angaben kommen aus Plex, an den Dateien ändert sich nichts.", [icon(film ? "film" : "tv"), film ? "Filme" : "Serien"], neuBtn));
  const box = h("div"); main.append(box);
  const ignorieren = async (keys, an) => { try { await api("POST", "/api/ignoriert", { bereich: "qualitaet", schluessel: keys, an }); load(false); } catch (e) { toast(e.message, "err"); } };
  const merken = async v => { try { await api("POST", "/api/merkliste", v); toast("In der Merkliste eingetragen", "ok"); } catch (e) { toast(e.message, "err"); } };
  const poster = (bild, ic) => plexCover({ bild, typ: ic === "film" ? "Film" : "Serie" }, "np-mini");
  const f = store.get("qual_" + bereich, { sort: "standard" });
  const SORT = [["standard", film ? "Auflösung" : "Anzahl"], ["titel", "Titel"], ["bewertung", "Bewertung"], ["eigene", "Eigene Bewertung"]];
  const ordne = (arr, name) => { const a = [...arr];
    if (f.sort === "titel") a.sort((x, y) => name(x).localeCompare(name(y), LOCALE));
    else if (f.sort === "bewertung" || f.sort === "eigene") a.sort((x, y) => (y[f.sort] ?? -1) - (x[f.sort] ?? -1) || name(x).localeCompare(name(y), LOCALE));
    return a; };
  const noten = v => [v.bewertung != null ? h("span", { class: "badge", title: "Bewertung aus Plex" }, "★ " + v.bewertung.toFixed(1)) : null,
    v.eigene != null ? h("span", { class: "badge accent", title: "Eigene Bewertung" }, "♥ " + v.eigene.toFixed(1)) : null];
  const sortSeg = () => h("div", { class: "seg" }, SORT.map(([k, l]) => h("button", { class: f.sort === k ? "on" : "", onclick: () => { f.sort = k; store.set("qual_" + bereich, f); load(false); } }, l)));
  async function load(neu) {
    box.replaceChildren(h("div", { class: "card row" }, h("span", { class: "spin" }), "Plex wird abgefragt …"));
    let d;
    try { d = await api("GET", `/api/qualitaet?bereich=${bereich}&neu=${neu ? "true" : "false"}`); } catch (e) { box.replaceChildren(plexFehler(e)); return; }
    const zahl = (von, bis) => d.verteilung.filter(([s]) => s >= von && s < bis).reduce((n, [, c]) => n + c, 0);
    const regel = h("div", { class: "card" }, h("div", { class: "f" }, "Gewünschte Mindestauflösung",
      h("div", {}, h("div", { class: "seg" }, d.stufen.map(st => h("button", { class: d.min === st ? "on" : "", onclick: async () => {
        try { await api("POST", "/api/qualitaet", { bereich, min: st }); load(false); } catch (e) { toast(e.message, "err"); } } }, st ? pLabel(st) : "aus")))),
      h("div", { class: "small", style: { fontWeight: 400 } }, "Breitbildfilme zählen nach ihrer Breite: 1920×800 gilt als 1080p, 1280×534 als 720p.")));
    const stats = h("div", { class: "stats", style: { marginTop: "16px" } },
      h("div", { class: "stat " + (d.verstoesse ? "err" : "ok") }, h("div", { class: "n" }, d.verstoesse), h("div", { class: "l" }, d.min ? T("unter") + " " + pLabel(d.min) : "Regel aus")),
      h("div", { class: "stat" }, h("div", { class: "n" }, zahl(1, 720)), h("div", { class: "l" }, "SD")),
      h("div", { class: "stat" }, h("div", { class: "n" }, zahl(720, 1080)), h("div", { class: "l" }, "720p")),
      h("div", { class: "stat" }, h("div", { class: "n" }, zahl(1080, 2160)), h("div", { class: "l" }, "1080p")),
      h("div", { class: "stat" }, h("div", { class: "n" }, zahl(2160, 1e9)), h("div", { class: "l" }, "4K")),
      h("div", { class: "stat" }, h("div", { class: "n" }, d.gesamt), h("div", { class: "l" }, film ? "Filme in Plex" : "Episoden in Plex")));
    const ign = d.ignoriert.length ? h("div", { class: "small muted", style: { margin: "0 0 12px" } }, `${d.ignoriert.length} ignoriert · `,
      h("a", { href: "#", onclick: ev => { ev.preventDefault(); ignorieren(d.ignoriert, false); } }, "wieder anzeigen")) : null;
    const liste = h("div", {});
    const notiz = v => `${T("nur")} ${pLabel(v.stufe)}${v.px ? " (" + v.px + ")" : ""}, ${T("gewünscht mindestens")} ${pLabel(d.min)}`;
    if (!d.min) liste.append(h("div", { class: "card empty" }, "Die Regel ist ausgeschaltet."));
    else if (!d.verstoesse) liste.append(h("div", { class: "card" }, h("div", { class: "iss ok" }, icon("check"), h("span", {}, "Alles erfüllt die Mindestauflösung."))));
    else if (film) {
      const such = h("input", { class: "inp", placeholder: "Titel filtern", style: { maxWidth: "320px" } });
      const zeilen = h("div", { class: "folgen" });
      const zeige = () => {
        const q = such.value.trim().toLowerCase(), treffer = ordne(d.filme, v => v.titel).filter(v => !q || v.titel.toLowerCase().includes(q));
        zeilen.replaceChildren(...treffer.slice(0, 200).map(v => h("div", { class: "folge" }, poster(v.bild, "film"),
          h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, v.titel, v.jahr ? h("span", { class: "muted" }, ` (${v.jahr})`) : null),
            h("div", { class: "row wrap", style: { gap: "6px", marginTop: "3px" } }, h("span", { class: "badge " + (v.stufe < 720 ? "err" : "warn") }, pLabel(v.stufe)), v.px ? h("span", { class: "small muted mono" }, v.px) : null, noten(v)),
            h("div", { class: "mono muted small ellipsis", title: v.datei }, base(v.datei))),
          h("button", { class: "btn sm", onclick: () => merken({ titel: v.titel + (v.jahr ? ` (${v.jahr})` : ""), typ: "Film", grund: "Schlechte Qualität", notiz: notiz(v), datei: v.datei }) }, icon("bookmark"), "Merken"),
          h("button", { class: "btn sm ghost", title: "So gewollt: nicht mehr anzeigen", onclick: () => ignorieren([v.datei], true) }, icon("check"), "Ignorieren"))),
          treffer.length > 200 ? h("div", { class: "small muted", style: { padding: "10px 4px" } }, `${treffer.length - 200} weitere – Filter nutzen.`) : "");
      };
      such.addEventListener("input", zeige); zeige();
      liste.append(h("div", { class: "card" }, h("div", { class: "row wrap", style: { marginBottom: "10px" } }, h("h2", { style: { margin: 0 } }, icon("film"), "Unter der Mindestauflösung"), h("span", { class: "spacer" }), such),
        h("div", { class: "row wrap", style: { marginBottom: "10px" } }, h("span", { class: "small muted" }, "Sortieren nach"), sortSeg()), zeilen));
    } else {
      liste.append(h("div", { class: "row wrap", style: { marginBottom: "10px" } }, h("span", { class: "small muted" }, "Sortieren nach"), sortSeg()));
      liste.append(h("div", { class: "col", style: { gap: "8px" } }, ordne(d.serien, g => g.kopf).slice(0, 200).map(g => {
        const body = h("div", { class: "box-body folgen" });
        const det = h("details", { class: "box" }, h("summary", { class: "qsum" }, icon("chev", "chev"), poster(g.bild, "tv"),
          h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, g.kopf),
            h("div", { class: "small muted", style: { fontWeight: 400 } }, `${g.anzahl} von ${g.gesamt} Episoden · ` + T("schlechteste") + " " + pLabel(g.schlechteste)),
            h("div", { class: "row wrap", style: { gap: "6px", marginTop: "3px" } }, noten(g))),
          h("button", { class: "btn sm", onclick: ev => { ev.preventDefault(); merken({ titel: g.kopf, typ: "Serie", grund: "Schlechte Qualität",
            notiz: `${g.anzahl}/${g.gesamt} ${T("Episoden")} ${T("unter")} ${pLabel(d.min)} (${T("schlechteste")} ${pLabel(g.schlechteste)})` }); } }, icon("bookmark"), "Merken"),
          h("button", { class: "btn sm ghost", title: "So gewollt: nicht mehr anzeigen", onclick: ev => { ev.preventDefault(); ignorieren(g.episoden.map(e => e.datei), true); } }, icon("check"), "Ignorieren")), body);
        det.addEventListener("toggle", () => { if (det.open && !body.childNodes.length) body.append(...g.episoden.slice(0, 400).map(e => h("div", { class: "folge" },
          h("span", { class: "mono muted", style: { width: "62px", flex: "none" } }, e.nr),
          h("div", { class: "grow", style: { minWidth: 0 } }, h("div", { class: "nm" }, e.titel || "–"), h("div", { class: "mono muted small ellipsis", title: e.datei }, base(e.datei))),
          h("span", { class: "badge " + (e.stufe < 720 ? "err" : "warn") }, pLabel(e.stufe)), e.px ? h("span", { class: "small muted mono" }, e.px) : null,
          h("button", { class: "btn sm ghost", onclick: () => ignorieren([e.datei], true) }, icon("check"), "Ignorieren")))); });
        return det;
      })), d.serien.length > 200 ? h("div", { class: "small muted", style: { marginTop: "12px" } }, `${d.serien.length - 200} weitere Serien.`) : "");
    }
    box.replaceChildren(...[regel, stats, ign, liste, d.unbekannt ? h("div", { class: "small muted", style: { marginTop: "12px" } }, `${d.unbekannt} ohne Angabe zur Auflösung in Plex.`) : null].filter(Boolean));
  }
  load(false);
}

async function viewPlex(main) {
  main.append(pageHead("Läuft gerade", "Was über deinen Plex-Server abgespielt wird. Fehler lassen sich direkt melden.", [icon("play"), "Plex"]));
  const box = h("div", {}); main.append(box);
  let st;
  try { st = await api("GET", "/api/plex/status"); } catch (e) { box.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  if (!st.verbunden) { plexConnect(box, st); return; }
  const list = h("div", { class: "grid cols-2" });
  const head = h("div", { class: "card", style: { marginBottom: "16px" } }, h("div", { class: "row wrap" },
    h("span", { class: "badge " + (st.fehler ? "err" : "ok") }, h("i", { class: "dot" }), st.fehler ? "Fehler" : "verbunden"),
    h("div", {}, h("b", {}, st.server || "Plex"), h("div", { class: "small muted mono" }, [st.url, st.konto ? "Konto " + st.konto : null].filter(Boolean).join(" · "))),
    h("span", { class: "spacer" }),
    h("button", { class: "btn", onclick: async () => {
      const ok = await modal({ title: "Plex trennen", body: h("p", { style: { margin: 0 } }, "Currator vergisst den Zugang. In Plex unter „Autorisierte Geräte“ bleibt der Eintrag „Currator“ stehen, bis du ihn dort entfernst."),
        actions: [{ label: "Abbrechen", value: false }, { label: "Trennen", kind: "danger", value: true }] });
      if (ok) { await api("POST", "/api/plex/trennen"); route(); }
    } }, "Trennen")),
    st.fehler ? h("div", { class: "iss err", style: { marginTop: "12px" } }, icon("alert"), h("span", {}, st.fehler)) : null);
  box.append(head, list);
  const load = async () => {
    if (document.querySelector(".overlay")) return;     // offenen Dialog nicht stören
    try {
      const ss = await api("GET", "/api/plex/wiedergaben");
      list.replaceChildren(...(ss.length ? ss.map(s => sessionCard(s, reportSession)) : [h("div", { class: "card empty", style: { gridColumn: "1 / -1" } }, "Im Moment wird nichts abgespielt.")]));
    } catch (e) { list.replaceChildren(h("div", { class: "card", style: { gridColumn: "1 / -1" } }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); }
  };
  await load(); viewTimer = setInterval(load, 5000);
}

function plexConnect(box, st) {
  const url = h("input", { class: "inp mono", value: st.url || "", placeholder: "http://NAS-Name:32400" });
  const out = h("div", {});
  const btn = h("button", { class: "btn primary lg", onclick: async () => {
    btn.disabled = true;
    try {
      await api("POST", "/api/plex/server", { url: url.value });
      const pin = await api("POST", "/api/plex/pin");
      out.replaceChildren(h("div", { class: "pin" },
        h("div", { class: "small muted" }, "1. Öffne auf einem beliebigen Gerät"), h("a", { class: "pin-link", href: "https://plex.tv/link", target: "_blank", rel: "noopener" }, "plex.tv/link"),
        h("div", { class: "small muted" }, "2. Melde dich an und gib diesen Code ein"), h("div", { class: "pin-code" }, pin.code),
        h("div", { class: "row small muted", style: { justifyContent: "center" } }, h("span", { class: "spin" }), "wartet auf Bestätigung …")));
      const ende = Date.now() + pin.gueltig * 1000;
      clearInterval(viewTimer);
      viewTimer = setInterval(async () => {
        if (Date.now() > ende) { clearInterval(viewTimer); out.replaceChildren(h("div", { class: "iss warn" }, icon("clock"), h("span", {}, "Der Code ist abgelaufen. Bitte neu verbinden."))); btn.disabled = false; return; }
        try { const r = await api("GET", "/api/plex/pin/" + pin.id); if (r.verbunden) { clearInterval(viewTimer); toast("Plex verbunden", "ok"); route(); } } catch (e) { }
      }, 2500);
    } catch (e) { toast(e.message, "err"); btn.disabled = false; }
  } }, icon("link"), "Mit Plex verbinden");
  box.append(h("div", { class: "card" }, h("h2", {}, icon("link"), "Plex verbinden"),
    h("p", { class: "muted", style: { marginTop: 0 } }, "Einmalig koppeln, wie bei einem Fernseher: Currator zeigt einen Code, du bestätigst ihn in deinem Plex-Konto. Danach sieht sie laufende Wiedergaben aller Benutzer und Geräte deines Servers. Der Zugang bleibt auf diesem Rechner gespeichert und lässt sich in Plex unter „Autorisierte Geräte“ jederzeit entziehen."),
    h("div", { class: "form-grid" }, h("label", { class: "f s4" }, "Adresse des Plex-Servers", url)),
    h("div", { class: "row", style: { marginTop: "14px" } }, btn), out));
}

// ------------------------------------------------------------------ Merkliste
const GRUND_BADGE = { "Fehlerhaft": "err", "Schlechte Qualität": "warn", "Folge oder Teil fehlt": "warn", "Falsche Reihenfolge / Titel / Cover": "info", "Künftiges Release": "accent", "Sonstiges": "" };
const TYP_ICON = { "Hörbuch": "headphones", "Hörspiel": "headphones", "Film": "film", "Serie": "tv", "Musik": "music", "Sonstiges": "file" };
async function viewMerk(main) {
  const f = store.get("merk", { zeige: "offen" });
  let d;
  try { d = await api("GET", "/api/merkliste"); } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  const heute = new Date().toISOString().slice(0, 10);
  const offen = d.eintraege.filter(e => !e.erledigt).length;
  main.append(pageHead("Merkliste", "Titel, die fehlerhaft sind, in schlechter Qualität vorliegen, unvollständig sind oder noch erscheinen.", [icon("bookmark"), "Plex"],
    h("button", { class: "btn primary", onclick: () => merkForm(d) }, icon("plus"), "Eintrag")));
  const seg = h("div", { class: "seg" }, [["offen", `Offen (${offen})`], ["erledigt", "Erledigt"], ["alle", "Alle"]].map(([v, l]) =>
    h("button", { class: f.zeige === v ? "on" : "", onclick: () => { f.zeige = v; store.set("merk", f); route(); } }, l)));
  main.append(h("div", { class: "row", style: { marginBottom: "14px" } }, seg));
  const zeige = d.eintraege.filter(e => f.zeige === "alle" || (f.zeige === "erledigt") === !!e.erledigt).sort((a, b) => (b.erstellt || "").localeCompare(a.erstellt || ""));
  if (!zeige.length) { main.append(h("div", { class: "card empty" }, f.zeige === "offen" ? "Keine offenen Einträge." : "Keine Einträge.")); return; }
  main.append(h("div", { class: "col" }, zeige.map(e => {
    const thumb = e.pfad ? thumbBox(e.pfad, TYP_ICON[e.typ] || "file") : h("div", { class: "fi" }, icon(TYP_ICON[e.typ] || "file"));
    thumb.classList.add("np-mini");
    const faellig = e.faellig && !e.erledigt && e.faellig <= heute;
    return h("div", { class: "card merk" + (e.erledigt ? " done" : "") }, thumb,
      h("div", { class: "grow", style: { minWidth: 0 } },
        h("div", { class: "row wrap", style: { gap: "8px" } }, h("span", { class: "badge " + (GRUND_BADGE[e.grund] || "") }, e.grund), h("span", { class: "badge" }, e.typ),
          e.faellig ? h("span", { class: "badge " + (faellig ? "ok" : "") }, icon("clock"), (faellig ? "fällig seit " : "erscheint ") + e.faellig.split("-").reverse().join(".")) : null,
          h("span", { class: "small muted" }, new Date(e.erstellt).toLocaleDateString(LOCALE))),
        h("div", { class: "np-title", style: { fontSize: "15px" } }, e.titel),
        e.track || e.stelle != null ? h("div", { class: "np-sub" }, [e.track, e.stelle != null ? "Stelle " + ms(e.stelle) : null].filter(Boolean).join(" · ")) : null,
        e.notiz ? h("div", { style: { marginTop: "6px", whiteSpace: "pre-wrap" } }, e.notiz) : null,
        e.datei || e.pfad ? h("div", { class: "mono muted small ellipsis", style: { marginTop: "6px" }, title: e.datei || e.pfad }, e.datei || e.pfad) : null),
      h("div", { class: "col", style: { gap: "6px" } },
        h("button", { class: "btn sm", onclick: async () => { await api("PATCH", "/api/merkliste/" + e.id, { erledigt: !e.erledigt }); route(); } }, icon(e.erledigt ? "refresh" : "check"), e.erledigt ? "Wieder öffnen" : "Erledigt"),
        h("button", { class: "btn sm ghost", title: "Eintrag löschen", onclick: async () => {
          const ok = await modal({ title: "Eintrag löschen", body: h("p", { style: { margin: 0 } }, `„${e.titel}“ aus der Merkliste entfernen? An den Medien ändert sich nichts.`), actions: [{ label: "Abbrechen", value: false }, { label: "Löschen", kind: "danger", value: true }] });
          if (ok) { await api("DELETE", "/api/merkliste/" + e.id); route(); }
        } }, icon("trash"), "Löschen")));
  })));
}

async function merkForm(d) {
  const v = { titel: "", typ: d.typen[0], grund: d.gruende[0], notiz: "", pfad: "", faellig: "" };
  const inp = (k, props = {}) => h("input", { class: "inp", value: v[k], oninput: e => { v[k] = e.target.value; }, ...props });
  const sel = (k, list) => h("select", { class: "inp", onchange: e => { v[k] = e.target.value; } }, list.map(x => h("option", { value: x }, x)));
  const body = h("div", { class: "form-grid" },
    h("label", { class: "f s6" }, "Titel", inp("titel", { placeholder: "z. B. Serie – Folge 12" })),
    h("label", { class: "f s3" }, "Art", sel("typ", d.typen)), h("label", { class: "f s3" }, "Grund", sel("grund", d.gruende)),
    h("label", { class: "f s6" }, "Notiz", h("textarea", { class: "inp", rows: 3, oninput: e => { v.notiz = e.target.value; } })),
    h("label", { class: "f s4" }, "Ordner auf dem NAS (optional, für das Cover)", inp("pfad", { class: "inp mono" })),
    h("label", { class: "f s2" }, "Erscheint am", inp("faellig", { type: "date" })));
  const ok = await modal({ title: "Neuer Eintrag", body, actions: [{ label: "Abbrechen", value: false }, { label: "Speichern", kind: "primary", value: true }] });
  if (!ok) return;
  try { await api("POST", "/api/merkliste", v); toast("Eingetragen", "ok"); route(); } catch (e) { toast(e.message, "err"); }
}

// ------------------------------------------------------------------ Einstellungen: Ordner
async function viewSettings(main) {
  main.append(pageHead("Einstellungen", "Welche Ordner sind Hörbücher, Filme und Serien? Die Stammordner kommen aus der Docker- bzw. Startdatei, die Feinheiten legst du hier fest.", [icon("drive"), "System"]));
  let d;
  try { d = await api("GET", "/api/einstellungen"); } catch (e) { main.append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, e.message)))); return; }
  main.append(h("div", { class: "card" }, h("h2", {}, icon("drive"), "Stammordner"),
    d.stamm.length ? h("div", { class: "col" }, d.stamm.map(s => h("div", { class: "row wrap" }, h("b", { style: { width: "110px" } }, s.name), h("span", { class: "mono break grow" }, s.path),
      h("span", { class: "badge " + (s.vorhanden ? "ok" : "err") }, s.vorhanden ? "erreichbar" : "nicht erreichbar"))))
      : h("div", { class: "iss warn" }, icon("info"), h("span", {}, "Keine Stammordner festgelegt (ROOT_FOLDERS). Änderbar sind dann nur die Vorgaben aus der Startdatei.")),
    h("div", { class: "small muted", style: { marginTop: "10px" } }, "Festgelegt über ROOT_FOLDERS in der Compose- bzw. Startdatei, z. B. Media=/media,Downloads=/downloads. Nur darunter lassen sich Ordner wählen.")));
  const werte = {}; d.felder.forEach(f => { werte[f.key] = f.eigen ? f.pfad : ""; });
  const speichern = h("button", { class: "btn primary", onclick: async () => {
    speichern.disabled = true;
    try { await api("POST", "/api/einstellungen", { pfade: werte }); S.config = await api("GET", "/api/config"); toast("Gespeichert – wirkt sofort", "ok"); route(); }
    catch (e) { toast(e.message, "err"); speichern.disabled = false; }
  } }, icon("check"), "Speichern");
  const bereiche = [...new Set(d.felder.map(f => f.bereich))];
  for (const b of bereiche) {
    main.append(h("div", { class: "card", style: { marginTop: "16px" } }, h("h2", {}, icon({ "Hörbücher": "headphones", "Filme": "film", "Serien": "tv", "Musik": "music" }[b] || "folder"), b),
      h("div", { class: "col", style: { gap: "14px" } }, d.felder.filter(f => f.bereich === b).map(f => {
        const inp = h("input", { class: "inp mono", value: werte[f.key], placeholder: f.standard, oninput: e => { werte[f.key] = e.target.value.trim(); } });
        const wahl = h("button", { class: "btn", onclick: async () => {
          let chosen = null;
          const fb = fileBrowser({ start: inp.value || (d.stamm[0] && d.stamm[0].path) || f.standard, pickLabel: "Wählen", onPick: p => { chosen = p; $(".overlay .modal-f .btn.primary")?.click(); } });
          const r = await modal({ title: `${b} – ${f.name}`, body: fb, wide: true, actions: [{ label: "Abbrechen", value: false }, { label: "Übernehmen", kind: "primary", value: true }] });
          if (r && chosen) { inp.value = chosen; werte[f.key] = chosen; }
        } }, icon("folder"), "Durchsuchen");
        return h("label", { class: "f" }, h("span", {}, f.name, h("span", { style: { fontWeight: 400 } }, " – " + f.hilfe)),
          h("div", { class: "row" }, inp, wahl),
          h("div", { class: "row wrap small", style: { fontWeight: 400 } }, h("span", { class: "badge " + (f.vorhanden ? "ok" : "err") }, f.vorhanden ? `erreichbar · ${f.ordner} Unterordner` : "Ordner fehlt"),
            h("span", { class: "muted mono break" }, f.pfad), f.eigen ? null : h("span", { class: "muted" }, "(Vorgabe aus der Startdatei)")));
      }))));
  }
  main.append(h("div", { class: "row", style: { marginTop: "16px" } }, h("span", { class: "small muted" }, "Leeres Feld = Vorgabe aus der Startdatei."), h("span", { class: "spacer" }), speichern));
}

// ------------------------------------------------------------------ Platzhalter
const SOON = {
  filme: { icon: "film", plan: ["Ordner- und Dateinamen nach Plex/Jellyfin-Schema (Titel (Jahr))", "Metadaten und Poster von TMDB", "Untertitel und Tonspuren prüfen (Sprache, Forced)", "Duplikate und bessere Versionen erkennen (Auflösung, Codec, HDR)"] },
  serien: { icon: "tv", plan: ["Staffel-/Episoden-Schema S01E01 prüfen und umbenennen", "fehlende Episoden je Staffel anzeigen", "Episodentitel und Poster von TMDB/TVDB", "Specials und Doppelfolgen sauber einsortieren"] },
  musik: { icon: "music", plan: ["Tags gegen MusicBrainz abgleichen (Album-Artist, Jahr, Tracknummern)", "Cover in voller Auflösung einbetten", "Compilations und Disc-Nummern korrekt setzen", "Doppelte Alben und fehlende Tracks finden"] },
};
function viewSoon(key) {
  const main = $("#main"); const c = S.config.kategorien[key]; const s = SOON[key];
  main.append(pageHead(c.name, "Dieser Bereich ist vorbereitet, die Werkzeuge folgen.", [icon(s.icon), c.name]),
    h("div", { class: "card placeholder" }, h("div", { class: "big" }, icon(s.icon)),
      h("h2", { style: { justifyContent: "center", fontSize: "18px" } }, c.name, h("span", { class: "badge" }, "geplant")),
      h("p", { class: "muted", style: { maxWidth: "520px", margin: "0 auto" } }, "Gleicher Ablauf wie bei den Hörbüchern: Quelle wählen oder hochladen, prüfen, Metadaten anpassen, einpflegen."),
      h("div", { class: "plan-list" }, s.plan.map(t => h("div", {}, icon("sparkle"), t))),
      h("div", { class: "row", style: { justifyContent: "center", marginTop: "20px" } }, icon("drive"), h("span", { class: "mono muted" }, c.lib),
        c.vorhanden ? h("span", { class: "badge ok" }, "Ordner eingebunden") : h("span", { class: "badge" }, "noch nicht eingebunden"))));
}

// ------------------------------------------------------------------ Start
(async function init() {
  shell();
  try { S.config = await api("GET", "/api/config"); }
  catch (e) { $("#main").append(h("div", { class: "card" }, h("div", { class: "iss err" }, icon("alert"), h("span", {}, "Server nicht erreichbar: " + e.message)))); return; }
  $("#ver").textContent = "Version " + S.config.version;
  renderAccents();
  if (["analyse", "einpflegen"].includes(S.imp.step)) S.imp.step = "quelle";
  window.addEventListener("hashchange", route);
  route(); refreshJobChip();
  pollJobs = setInterval(refreshJobChip, 8000);
})();
