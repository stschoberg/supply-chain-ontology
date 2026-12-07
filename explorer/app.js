// The explorer: the bulk fuel study as a catalog, and SPARQL over it, in the visitor's tab.
//
// The study has four kinds of thing (sco.catalog): the ontologies under test, the records, the
// two graphs we made from the records in SCRO's terms, and the questions asked of each graph. The
// catalog loads first; the dataset loads the first time a view needs it. Routes:
//   #/                  overview      #/<asset id>@<tab>[/<item>]   an asset page
//   #/thing/<iri>       one node, in every graph that mentions it
//   #/class/<iri>       one class: its layer, its ancestry, its instances in each graph
//   #/query             the SPARQL console

import init, {Store} from "./vendor/web.js";

const REPO = "https://github.com/stschoberg/supply-chain-ontology";
const RDFS = "http://www.w3.org/2000/01/rdf-schema#";
const OWL = "http://www.w3.org/2002/07/owl#";
const TABS = {
  records: ["overview"],
  table: ["rows", "columns", "lineage"],
  graph: ["classes", "diagram", "lineage"],
};
const TAB_NAMES = {overview: "Overview", rows: "Rows", columns: "Columns", classes: "Classes", tables: "Tables", lineage: "Lineage", diagram: "Diagram",
  run: "Run"};
const KIND = {ontology: "Ontology", records: "Records", table: "Table", graph: "Graph", question: "Question"};
const CHECK = new URLSearchParams(location.search).has("check");

const $ = (sel, el = document) => el.querySelector(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const num = (n) => (n ?? 0).toLocaleString("en-US");
const of = (type) => Object.values(assets).filter((a) => a.type === type);

let cat, assets, store, labels = new Map(), graphOf = new Map(), layerOf = new Map();
let dataReady = null;

// ------------------------------------------------------------------ data

async function loadCatalog() {
  cat = await (await fetch("catalog.json")).json();
  assets = cat.assets;
  for (const a of Object.values(assets)) {
    if (a.graph) graphOf.set(a.graph, {asset: a, inferred: false});
    if (a.inferredGraph) graphOf.set(a.inferredGraph, {asset: a, inferred: true});
    for (const c of a.classes || []) layerOf.set(c, a);
  }
  // Each table of the records is a page of its own, like a graph.
  for (const r of Object.values(assets).filter((a) => a.type === "records")) {
    for (const t of r.tables) {
      assets[`table/${t.name}`] = {id: `table/${t.name}`, type: "table", title: t.name, summary: t.definition,
        path: t.path, url: `${REPO}/blob/main/${t.path}`, records: r.id, table: t,
        stats: {rows: t.rows.length, columns: t.columns.length}};
    }
  }
}

// The rules, in either graph, that read a table's rows: those that name its row class.
function rulesReading(t) {
  const local = t.rowClass.split(/[/#]/).pop();
  const pattern = new RegExp(`:${local}\\b`);
  return Object.values(assets).filter((g) => g.type === "graph")
    .map((g) => ({graph: g, rules: g.rules.filter((r) => pattern.test(r.query.replace(/^#.*$/gm, "")))}));
}

function data() {
  dataReady ??= (async () => {
    await init();
    store = new Store();
    const response = await fetch(`data/${cat.dataset}`);
    const text = await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).text();
    store.load(text, {format: "application/n-quads"});
    for (const b of select(`SELECT ?x ?l WHERE { GRAPH ?g { ?x <${RDFS}label> ?l } }`)) {
      if (!labels.has(b.x.value)) labels.set(b.x.value, b.l.value);
    }
  })();
  return dataReady;
}

function select(sparql, union = true) {
  const options = {results_format: "application/sparql-results+json"};
  if (union && !/^\s*FROM\s/im.test(sparql)) options.use_default_graph_as_union = true;
  return JSON.parse(store.query(sparql, options)).results.bindings;
}

function shorten(iri) {
  for (const [prefix, ns] of Object.entries(cat.prefixes)) {
    if (iri.startsWith(ns) && iri.length > ns.length) return `${prefix}:${iri.slice(ns.length)}`;
  }
  return iri.split(/[/#]/).filter(Boolean).pop() || iri;
}
const nameOf = (iri) => labels.get(iri) || shorten(iri);
const classLink = (c) => `<a href="#/class/${encodeURIComponent(c)}">${esc(nameOf(c))}</a>`;

function term(t) {
  if (!t) return "";
  if (t.type === "uri") return `<a href="#/thing/${encodeURIComponent(t.value)}" title="${esc(t.value)}">${esc(nameOf(t.value))}</a>`;
  if (t.type === "bnode") return `<span class="status">(blank)</span>`;
  return esc(t.value);
}

// N-Triples terms, for a rule's triples, which come from the build rather than the store.
function ntTerm(s) {
  if (s.startsWith("<")) return {type: "uri", value: s.slice(1, -1)};
  if (s.startsWith("_:")) return {type: "bnode", value: s};
  const m = s.match(/^"((?:[^"\\]|\\.)*)"/);
  return {type: "literal", value: m ? JSON.parse(`"${m[1]}"`) : s};
}
function ntTriple(line) {
  const m = line.match(/^(\S+) (\S+) (.+) \.$/);
  return m ? [ntTerm(m[1]), ntTerm(m[2]), ntTerm(m[3])] : null;
}

// ------------------------------------------------------------------ markdown

// Render a repository Markdown file, pointing its relative links at the asset they name when the
// catalog has one, and at GitHub otherwise.
const byPath = new Map();
function md(text, path = "") {
  const el = document.createElement("div");
  el.className = "prose";
  el.innerHTML = marked.parse(text || "");
  const dir = path.replace(/[^/]*$/, "");
  for (const a of el.querySelectorAll("a[href]")) {
    const href = a.getAttribute("href");
    if (/^(https?:|#|mailto:)/.test(href)) continue;
    const [target, anchor] = href.split("#");
    const resolved = new URL(target || ".", `https://x/${dir}`).pathname.slice(1).replace(/\/$/, "");
    const asset = byPath.get(resolved);
    a.href = asset ? href(asset) : `${REPO}/blob/main/${resolved}${anchor ? `#${anchor}` : ""}`;
  }
  return el.outerHTML;
}

// ------------------------------------------------------------------ rail and panel

// The rail has two modes: the overview, and Explore, whose panel is one tree of everything: the
// graphs we built, with their classes and rules, then the records they were built from, then the
// queries over them. The tree finds things; their pages show the detail.
const ICONS = {
  overview: `<path d="M3 10.5 12 4l9 6.5V20h-6v-6H9v6H3z"/>`,
  explore: `<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>`,
};
const MODES = [["overview", "Overview", "#/"], ["explore", "Explore", "#/graph/scro-baseline"]];

const modeOf = (route) => (route ? "explore" : "overview");

// A tree node: {key, label, text (for the filter), icon, meta, href, children, cls}. A branch stays
// open or shut as the visitor left it; the one holding the current page opens, and so does every
// branch holding a match for the filter.
const opened = new Set();
let filter = "";
// A graph's classes are browsed on its Classes tab; the records' RDF, on a view of its own.
const browseTab = (a) => (a.type === "records" ? "rdf" : "classes");
const classHref = (a, iri) => `#/${a.id}@${browseTab(a)}/${encodeURIComponent(iri)}`;

const TREE_ICONS = {
  db: `<ellipse cx="12" cy="6" rx="7" ry="2.5"/><path d="M5 6v12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5V6"/><path d="M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5"/>`,
  table: `<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="M3.5 9.5h17M3.5 14.5h17M9.5 9.5v10"/>`,
  graph: `<circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.5 6.8l7-.6M7.2 9.2l3.6 6.6M16.8 8.3l-3.6 7.4"/>`,
  class: `<circle cx="12" cy="12" r="6.5"/>`,
  inferred: `<circle cx="12" cy="12" r="6.5" stroke-dasharray="2.6 2.4"/>`,
  ghost: `<circle cx="12" cy="12" r="6.5" stroke-dasharray="1 2.6"/>`,
  folder: `<path d="M3.5 7A1.5 1.5 0 0 1 5 5.5h4l2 2h8A1.5 1.5 0 0 1 20.5 9v8.5A1.5 1.5 0 0 1 19 19H5a1.5 1.5 0 0 1-1.5-1.5z"/>`,
  rule: `<path d="M9 4.5H7.5A1.5 1.5 0 0 0 6 6v4l-2 2 2 2v4a1.5 1.5 0 0 0 1.5 1.5H9M15 4.5h1.5A1.5 1.5 0 0 1 18 6v4l2 2-2 2v4a1.5 1.5 0 0 1-1.5 1.5H15"/>`,
  question: `<circle cx="12" cy="12" r="8"/><path d="M10 9.7a2.1 2.1 0 1 1 2.9 1.9c-.5.2-.9.7-.9 1.3v.4"/><path d="M12 16.3v.1"/>`,
  query: `<rect x="3.5" y="5" width="17" height="14" rx="1.5"/><path d="m7.5 9.5 2.5 2.5-2.5 2.5M12.5 14.5h4"/>`,
};

const node = (n) => ({text: (n.text ?? n.label ?? "").toLowerCase(), children: null, ...n});

function classNodes(a, list) {
  return list.map((c) => node({
    key: `${a.id}|${c.iri}`, label: esc(c.label || shorten(c.iri)), text: c.label || shorten(c.iri),
    icon: c.asserted ? "class" : "inferred", href: classHref(a, c.iri),
    meta: c.asserted ? c.asserted : `<span class="inf">${c.inferred}</span>`,
  }));
}

function graphChildren(a) {
  const asserted = a.contents.filter((c) => c.asserted), only = a.contents.filter((c) => !c.asserted);
  const classes = classNodes(a, asserted);
  if (only.length) {
    classes.push(node({key: `${a.id}|inferred`, label: "Inferred only", icon: "folder", cls: "muted",
      meta: only.length, children: classNodes(a, only)}));
  }
  return classes;
}

function dataTree() {
  const records = of("records").map((a) => node({
    key: a.id, label: esc(a.title), icon: "db", cls: "records", href: `#/${a.id}`,
    meta: `${a.stats.rows} rows`,
    children: a.tables.map((t) => node({
      key: `table/${t.name}`, label: `<span class="mono">${esc(t.name)}</span>`, text: t.name,
      icon: "table", href: `#/table/${t.name}`, meta: t.rows.length,
    })),
  }));
  const graphs = of("graph").map((a) => node({
    key: a.id, label: esc(a.title), icon: "graph", cls: "graph", href: `#/${a.id}`,
    meta: `${num(a.stats.asserted)} triples`,
    children: [
      node({key: `${a.id}@classes`, label: "Classes", icon: "folder", href: `#/${a.id}@classes`, meta: a.contents.length, children: graphChildren(a)}),
      node({key: `${a.id}@lineage`, label: "Rules", icon: "folder", href: `#/${a.id}@lineage`, meta: a.rules.length,
        children: a.rules.map((r) => node({key: `${a.id}@lineage/${r.id}`, label: `<span class="mono n">${r.id}</span>${esc(r.title)}`, text: r.title,
          icon: "rule", href: `#/${a.id}@lineage/${r.id}`}))}),
    ],
  }));
  return [{heading: "Graphs", nodes: graphs}, {heading: "Records", nodes: records}];
}

// The queries: the competency questions, each run against the graph it is asked of, the examples,
// and a blank one.
const questionHref = (q) => `#/query@${q.title}`;
function queryNodes() {
  return [
    node({key: "queries|questions", label: "Competency questions", icon: "folder", meta: of("question").length,
      children: of("question").map((q) => node({key: q.id, label: `<span class="mono n">${esc(q.title)}</span>${esc(q.summary)}`,
        text: `${q.title} ${q.summary}`, icon: "question", href: questionHref(q),
        meta: q.queries.map((x) => esc(assets[x.graph].title)).join(", ")}))}),
    node({key: "queries|examples", label: "Examples", icon: "folder", meta: cat.examples.length,
      children: cat.examples.map((e) => node({key: e.id, label: esc(e.title), icon: "query", href: `#/query@${e.id}`}))}),
    node({key: "queries|new", label: "New query", icon: "query", href: "#/query"}),
  ];
}

function renderTree(sections, route) {
  const needle = filter.trim().toLowerCase();
  const draw = (n, depth) => {
    const kids = (n.children || []).map((k) => draw(k, depth + 1)).filter(Boolean);
    if (needle && !n.text.includes(needle) && !kids.length) return "";
    const on = n.href && route === decodeURIComponent(n.href.slice(2));
    const body = `<span class="ico"><svg viewBox="0 0 24 24">${TREE_ICONS[n.icon] ?? ""}</svg></span><span class="label">${n.label}</span><span class="meta">${n.meta ?? ""}</span>`;
    const row = n.href ? `<a class="row ${n.cls ?? ""} ${on ? "on" : ""}" href="${n.href}">${body}</a>` : `<span class="row ${n.cls ?? ""}">${body}</span>`;
    if (!n.children?.length) return `<div class="leaf" style="--d:${depth}"><span class="chev"></span>${row}</div>`;
    const open = (needle && kids.length) || opened.has(n.key) || (n.href && route.startsWith(decodeURIComponent(n.href.slice(2))) && route !== "");
    return `<details style="--d:${depth}" data-key="${esc(n.key)}" ${open ? "open" : ""}><summary><span class="chev"></span>${row}</summary><div class="kids">${kids.join("")}</div></details>`;
  };
  return sections.map((sec) => {
    const rows = sec.nodes.map((n) => draw(n, 0)).filter(Boolean).join("");
    return rows ? `<div class="section">${esc(sec.heading)}</div>${rows}` : "";
  }).join("") || `<p class="status pad">No match.</p>`;
}

function renderNav() {
  const route = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
  const mode = modeOf(route);
  $("#rail").innerHTML = MODES.map(([id, label, href]) => `<a class="mode ${id === mode ? "on" : ""}" href="${href}" title="${label}">
    <svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[id]}</svg><span>${label}</span></a>`).join("");
  const trees = {explore: () => [...dataTree(), {heading: "Queries", nodes: queryNodes()}]};
  const tree = trees[mode];
  document.querySelector(".app").classList.toggle("nopanel", !tree);
  if (!tree) { $("#panel").innerHTML = ""; return; }
  const sections = tree();
  if ($("#panel").dataset.mode !== mode) {
    filter = "";
    $("#panel").dataset.mode = mode;
    $("#panel").innerHTML = `<div class="panel-head">${MODES.find(([id]) => id === mode)[1]}</div>
      <div class="filter"><input type="search" placeholder="Filter" aria-label="Filter the tree"></div><nav class="tree-nav"></nav>`;
    $("#panel input").addEventListener("input", (e) => { filter = e.target.value; drawTree(); });
  }
  const drawTree = () => {
    const nav = $("#panel .tree-nav");
    nav.innerHTML = renderTree(sections, route);
    for (const d of nav.querySelectorAll("details")) {
      d.addEventListener("toggle", () => { if (!filter) (d.open ? opened.add(d.dataset.key) : opened.delete(d.dataset.key)); });
    }
    // The row's link navigates; the caret beside it toggles.
    for (const a of nav.querySelectorAll("summary > a")) {
      a.addEventListener("click", (e) => { e.stopPropagation(); opened.add(a.closest("details").dataset.key); });
    }
  };
  drawTree();
  $("#panel .row.on")?.scrollIntoView({block: "nearest"});
}

// ------------------------------------------------------------------ pages

const page = (html) => { $("#main").innerHTML = `<div class="page">${html}</div>`; $("#main").scrollTop = 0; };
const pending = (id, text = "Loading…") => `<div id="${id}"><p class="status">${text}</p></div>`;
// The ontologies are the terms the graphs are written in, not pages of their own: they link to the
// pinned files they come from.
const href = (a) => (a.type === "ontology" ? a.url : `#/${a.id}`);
const link = (id) => assets[id] ? `<a href="${href(assets[id])}">${esc(assets[id].title)}</a>` : esc(id);

function statsLine(a) {
  const s = a.stats || {};
  return {
    records: () => `<b>${s.tables}</b> tables · <b>${s.rows}</b> rows · <b>${num(s.triples)}</b> triples`,
    graph: () => `<b>${num(s.asserted)}</b> triples asserted · <b>${num(s.inferred)}</b> inferred`,
    table: () => `<b>${s.rows}</b> rows · <b>${s.columns}</b> columns`,
  }[a.type]?.() ?? "";
}

// How an asset stands to the others: what it is built from, and what is built on it.
function relations(a) {
  const ids = (list, type) => (list || []).filter((id) => assets[id]?.type === type);
  const line = (label, list) => list.length ? `<span>${label} ${list.map(link).join(", ")}</span>` : "";
  return {
    records: () => line("Used to build", ids(a.downstream, "graph")),
    graph: () => line("Built from", ids(a.upstream, "records")) + `<span>by <a href="#/${a.id}@lineage">${a.rules.length} rules</a></span>`
      + line("in the terms of", ids(a.upstream, "ontology")) + `<a href="#/query@${a.id}">Query</a>`,
    table: () => line("In", [a.records]) + rulesReading(a.table).filter((x) => x.rules.length)
      .map((x) => `<span>read by <a href="#/${a.id}@lineage">${x.rules.length} rule${x.rules.length === 1 ? "" : "s"}</a> in ${link(x.graph.id)}</span>`).join("")
      + `<a href="#/query@${a.id}">Query</a>`,
  }[a.type]();
}

function header(a, tab) {
  const tabs = tabsOf(a).length > 1
    ? `<nav class="tabs">${tabsOf(a).map((t) => `<a href="#/${a.id}@${t}" class="${t === tab ? "on" : ""}">${TAB_NAMES[t]}</a>`).join("")}</nav>`
    : `<div class="tabs"></div>`;
  const title = esc(a.title);
  const line = a.type === "graph" ? a.contrast : a.summary;
  const lede = line ? `<p class="lede">${esc(line)}</p>` : "";
  return `<div class="crumbs"><span class="kind ${a.type}">${KIND[a.type]}</span></div>
    <h1>${title}</h1>${lede}
    <div class="meta">${statsLine(a) ? `<span>${statsLine(a)}</span>` : ""}${relations(a)}<a href="${a.url}">${esc(a.path)}</a></div>
    ${tabs}`;
}

const tabsOf = (a) => TABS[a.type];

async function assetPage(a, tab, item) {
  // A view without a tab of its own, like the records' RDF, opens by its route alone.
  tab = tabsOf(a).includes(tab) || VIEWS[a.type][tab] ? tab : tabsOf(a)[0];
  page(header(a, tab) + `<div id="body"></div>`);
  const body = $("#body");
  try {
    await VIEWS[a.type][tab](a, body, item);
  } catch (error) {
    body.innerHTML = `<p class="status error">${esc(error.message || error)}</p>`;
  }
}

function tripleTable(rows) {
  return `<div class="scroll"><table><thead><tr><th>Subject</th><th>Property</th><th>Object</th></tr></thead><tbody>
    ${rows.map((r) => `<tr class="${r.inferred ? "inferred" : ""}"><td>${term(r.s)}</td><td>${term(r.p)}</td><td>${term(r.o)}</td></tr>`).join("")}</tbody></table></div>`;
}

function resultsTable(bindings) {
  if (!bindings.length) return `<p class="empty">No rows.</p>`;
  const vars = Object.keys(bindings[0]);
  return `<div class="scroll"><table><thead><tr>${vars.map((v) => `<th>${esc(v)}</th>`).join("")}</tr></thead><tbody>
    ${bindings.map((b) => `<tr>${vars.map((v) => `<td>${term(b[v])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

// A graph browsed like a database: its classes, and each class as a table of its instances, one
// column per property. Values a reasoner inferred are green.
async function graphView(a, body, item) {
  const graphs = [a.graph, a.inferredGraph].filter(Boolean);
  if (!item) {
    const row = (c) => `<tr><td><a href="${classHref(a, c.iri)}">${esc(c.label || shorten(c.iri))}</a></td>${a.inferredGraph ? `<td class="status">${esc(layerOf.get(c.iri)?.title ?? "")}</td>` : ""}<td class="num">${c.asserted || ""}</td>${a.inferredGraph ? `<td class="num inferred-num">${c.inferred || ""}</td>` : ""}</tr>`;
    const head = `<tr><th>Class</th>${a.inferredGraph ? "<th>Defined in</th>" : ""}<th class="num">${a.inferredGraph ? "Asserted" : "Nodes"}</th>${a.inferredGraph ? `<th class="num">Inferred</th>` : ""}</tr>`;
    const asserted = a.contents.filter((c) => c.asserted), only = a.contents.filter((c) => !c.asserted);
    const intro = a.type === "records"
      ? `<p class="crumbs"><a href="#/${a.id}">${esc(a.title)}</a> › As RDF</p><p>The tables as RDF, one node per row and one property per column: ${num(a.stats.triples)} triples. The rules read this; it is not a product of its own.</p>` : "";
    body.innerHTML = `${intro}<table><thead>${head}</thead><tbody>${asserted.map(row).join("")}</tbody></table>
      ${only.length ? `<h2>Inferred only</h2><table><thead>${head}</thead><tbody>${only.map(row).join("")}</tbody></table>` : ""}`;
    return;
  }
  const c = a.contents.find((x) => x.iri === item) ?? {iri: item};
  body.innerHTML = `<p class="crumbs"><a href="#/${a.id}@${browseTab(a)}">${a.type === "records" ? "As RDF" : "Classes"}</a> › ${esc(c.label || shorten(item))}
    ${layerOf.has(item) ? `<span class="status"> · ${link(layerOf.get(item).id)} · <a href="#/class/${encodeURIComponent(item)}">definition</a></span>` : ""}</p>${pending("rows")}`;
  await data();
  const values = graphs.map((g) => `<${g}>`).join(" ");
  const triples = select(`SELECT ?x ?p ?o ?g WHERE { VALUES ?h { ${values} } VALUES ?g { ${values} } GRAPH ?h { ?x a <${item}> } GRAPH ?g { ?x ?p ?o } FILTER (?p != <http://www.w3.org/1999/02/22-rdf-syntax-ns#type>) }`, false);
  const nodes = new Map(), props = new Map();
  for (const t of triples) {
    const row = nodes.get(t.x.value) ?? nodes.set(t.x.value, {node: t.x, cells: new Map()}).get(t.x.value);
    if (t.p.value === `${RDFS}label`) continue;
    props.set(t.p.value, (props.get(t.p.value) ?? 0) + 1);
    const cell = row.cells.get(t.p.value) ?? row.cells.set(t.p.value, new Map()).get(t.p.value);
    if (!cell.has(t.o.value) || t.g.value === a.graph) cell.set(t.o.value, {term: t.o, inferred: t.g.value !== a.graph});
  }
  const columns = [...props].sort((x, y) => y[1] - x[1]).map(([p]) => p);
  const rows = [...nodes.values()].sort((x, y) => nameOf(x.node.value).localeCompare(nameOf(y.node.value), undefined, {numeric: true}));
  $("#rows").innerHTML = `<p class="status">${rows.length} node${rows.length === 1 ? "" : "s"} · ${columns.length} properties${a.inferredGraph ? ` · <span style="color:var(--inferred)">inferred</span> values in green` : ""}</p>
    <div class="scroll"><table class="grid"><thead><tr><th>Node</th>${columns.map((p) => `<th title="${esc(p)}">${esc(nameOf(p))}</th>`).join("")}</tr></thead><tbody>
    ${rows.map((r) => `<tr><td>${term(r.node)}</td>${columns.map((p) => `<td>${[...(r.cells.get(p)?.values() ?? [])].map((v) => `<div class="${v.inferred ? "inf" : ""}">${term(v.term)}</div>`).join("")}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

const push = (map, key, value) => (map.get(key) ?? map.set(key, []).get(key)).push(value);

// ------------------------------------------------------------------ graph explorer

// A node's colour is its BFO category, from its types (the inferred graph holds every superclass).
// Checked most specific first: a role is also a specifically dependent continuant.
const BFO = "http://purl.obolibrary.org/obo/BFO_";
const CATEGORIES = [
  ["material", `${BFO}0000040`, "Material entity"],
  ["process", `${BFO}0000015`, "Process"],
  ["role", `${BFO}0000023`, "Role"],
  ["information", `${BFO}0000031`, "Information (generically dependent)"],
  ["dependent", `${BFO}0000020`, "Quality or other dependent"],
  ["temporal", `${BFO}0000008`, "Temporal region"],
  ["immaterial", `${BFO}0000141`, "Site or other immaterial entity"],
];
const PRIORITY = ["role", "dependent", "process", "temporal", "material", "immaterial", "information"];
const RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type";
const SEED = "https://w3id.org/sco/data/synthetic/fuel/tank/ZA0001/T1/fuel";

function categoryOf(types) {
  for (const key of PRIORITY) if (types.has(CATEGORIES.find(([k]) => k === key)[1])) return key;
  return "none";
}
const cssVar = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

// One graph, walked a node at a time: start from one node, show its neighbours, and expand any of
// them. Edges a reasoner inferred are dashed, and hidden where the rules already link the pair.
class Explorer {
  constructor(container, info, asset, onExpand) {
    this.asset = asset;
    this.info = info;
    this.onExpand = onExpand;
    this.inferred = true;
    this.expanded = new Set();
    const color = (key) => cssVar(`--c-${key}`);
    this.cy = cytoscape({
      container,
      wheelSensitivity: 0.25,
      minZoom: 0.3,
      maxZoom: 1.6,
      style: [
        {selector: "node", style: {
          "background-color": (n) => color(n.data("cat")), width: 12, height: 12,
          label: "data(label)", "font-family": cssVar("--sans"), "font-size": 10, color: cssVar("--ink-2"),
          "text-valign": "bottom", "text-margin-y": 4, "text-wrap": "ellipsis", "text-max-width": 140,
        }},
        {selector: "node.open", style: {width: 16, height: 16, "border-width": 2, "border-color": cssVar("--ink")}},
        {selector: "node:selected", style: {"font-weight": 600, color: cssVar("--ink")}},
        {selector: "edge", style: {
          width: 1, "line-color": cssVar("--muted"), "target-arrow-color": cssVar("--muted"), "target-arrow-shape": "triangle",
          "arrow-scale": 0.7, "curve-style": "bezier", label: "", "font-size": 9, "font-family": cssVar("--sans"),
          color: cssVar("--muted"), "text-rotation": "autorotate", "text-background-color": cssVar("--bg"),
          "text-background-opacity": 1, "text-background-padding": 1,
        }},
        {selector: "edge.near", style: {label: "data(label)", width: 1.5, "line-color": cssVar("--ink-2"), "target-arrow-color": cssVar("--ink-2"), color: cssVar("--ink-2")}},
        {selector: "edge.inferred", style: {"line-style": "dashed", "line-color": cssVar("--inferred"), "target-arrow-color": cssVar("--inferred"), color: cssVar("--inferred")}},
      ],
    });
    this.cy.on("tap", "node", (e) => this.select(e.target.id(), true));
  }

  // Rings around the starting node, one per step away from it.
  layout() {
    const depth = new Map();
    this.cy.elements().bfs({roots: this.cy.getElementById(this.root), visit: (v, e, u, i, d) => { depth.set(v.id(), d); }});
    this.cy.layout({name: "concentric", concentric: (n) => 10 - (depth.get(n.id()) ?? 9), levelWidth: () => 1,
      minNodeSpacing: 60, animate: false, fit: true, padding: 40}).run();
  }

  graphs() { return [this.asset.graph, ...(this.inferred ? [this.asset.inferredGraph] : [])]; }

  has(iri) {
    const ask = `ASK { VALUES ?g { <${this.asset.graph}> <${this.asset.inferredGraph}> } GRAPH ?g { <${iri}> ?p ?o } }`;
    return JSON.parse(store.query(ask, {results_format: "application/sparql-results+json"})).boolean === true;
  }

  types(iris) {
    const out = new Map(iris.map((i) => [i, new Set()]));
    if (!iris.length) return out;
    const values = iris.map((i) => `<${i}>`).join(" ");
    for (const b of select(`SELECT ?n ?t WHERE { VALUES ?n { ${values} } VALUES ?g { <${this.asset.graph}> <${this.asset.inferredGraph}> } GRAPH ?g { ?n a ?t } }`, false)) {
      out.get(b.n.value).add(b.t.value);
    }
    return out;
  }

  addNodes(iris, near) {
    const fresh = iris.filter((i) => this.cy.getElementById(i).empty());
    const types = this.types(fresh);
    const at = near ? this.cy.getElementById(near).position() : {x: 0, y: 0};
    this.cy.add(fresh.map((i, k) => ({group: "nodes", data: {id: i, label: nameOf(i), cat: categoryOf(types.get(i))},
      position: {x: at.x + 90 * Math.cos((2 * Math.PI * k) / Math.max(fresh.length, 1)), y: at.y + 90 * Math.sin((2 * Math.PI * k) / Math.max(fresh.length, 1))}})));
  }

  expand(iri) {
    if (this.expanded.has(iri)) return;
    this.expanded.add(iri);
    const values = this.graphs().map((g) => `<${g}>`).join(" ");
    const skip = `FILTER (?p NOT IN (<${RDF_TYPE}>, <${OWL}sameAs>))`;
    const edges = [
      ...select(`SELECT ?s ?p ?o ?g WHERE { VALUES ?g { ${values} } BIND (<${iri}> AS ?s) GRAPH ?g { ?s ?p ?o FILTER isIRI(?o) ${skip} } }`, false),
      ...select(`SELECT ?s ?p ?o ?g WHERE { VALUES ?g { ${values} } BIND (<${iri}> AS ?o) GRAPH ?g { ?s ?p ?o FILTER isIRI(?s) ${skip} } }`, false),
    ].filter((e) => !layerOf.has(e.o.value) && !layerOf.has(e.s.value));
    // An inferred edge says nothing new where the rules already link the same pair.
    const pair = (e) => [e.s.value, e.o.value].sort().join(" ");
    const linked = new Set(edges.filter((e) => e.g.value === this.asset.graph).map(pair));
    const kept = edges.filter((e) => e.g.value === this.asset.graph || !linked.has(pair(e)));
    const neighbours = [...new Set(kept.map((e) => (e.s.value === iri ? e.o.value : e.s.value)))];
    const shown = neighbours.slice(0, 40);
    this.addNodes([iri], null);
    this.addNodes(shown, iri);
    const visible = new Set(shown.concat(iri));
    this.cy.add(kept.filter((e) => visible.has(e.s.value) && visible.has(e.o.value)).map((e) => ({group: "edges",
      data: {id: `${e.s.value} ${e.p.value} ${e.o.value}`, source: e.s.value, target: e.o.value, label: nameOf(e.p.value)},
      classes: e.g.value === this.asset.graph ? "" : "inferred"})).filter((e) => this.cy.getElementById(e.data.id).empty()));
    this.cy.getElementById(iri).addClass("open");
    this.more = neighbours.length - shown.length;
    this.layout();
  }

  select(iri, expand) {
    if (expand) {
      this.expand(iri);
      this.onExpand?.(iri);
    }
    this.focus(iri);
    const types = this.types([iri]).get(iri);
    const asserted = select(`SELECT ?t WHERE { GRAPH <${this.asset.graph}> { <${iri}> a ?t } }`, false).map((b) => b.t.value);
    const values = select(`SELECT ?p ?o ?g WHERE { VALUES ?g { ${this.graphs().map((g) => `<${g}>`).join(" ")} } GRAPH ?g { <${iri}> ?p ?o FILTER isLiteral(?o) } }`, false);
    const cat = CATEGORIES.find(([k]) => k === categoryOf(types));
    this.info.innerHTML = `<h3>${esc(nameOf(iri))}</h3>
      <p class="status">${cat ? `<i class="dot" style="background:var(--c-${cat[0]})"></i> ${esc(cat[2])} · ` : ""}${asserted.map(classLink).join(", ") || "no asserted type"} · <a href="#/thing/${encodeURIComponent(iri)}">node page</a>${this.more > 0 ? ` · ${this.more} more neighbours not shown` : ""}</p>
      ${values.length ? `<table><tbody>${values.filter((v) => v.p.value !== `${RDFS}label`).map((v) => `<tr class="${v.g.value === this.asset.graph ? "" : "inferred"}"><td>${term(v.p)}</td><td>${term(v.o)}</td></tr>`).join("")}</tbody></table>` : ""}`;
  }

  focus(iri) {
    this.cy.$(":selected").unselect();
    this.cy.edges().removeClass("near");
    this.cy.getElementById(iri).select().connectedEdges().addClass("near");
  }

  start(iri) {
    this.root = iri;
    this.cy.elements().remove();
    this.expanded.clear();
    this.select(iri, true);
  }
}

async function diagramView(a, body, item) {
  body.innerHTML = pending("explore");
  await data();
  const others = Object.values(assets).filter((g) => g.type === "graph" && g.id !== a.id);
  const nodes = select(`SELECT DISTINCT ?n ?l WHERE { GRAPH <${a.graph}> { ?n <${RDFS}label> ?l FILTER isIRI(?n) } } ORDER BY ?l`, false);
  const seed = item || (nodes.some((b) => b.n.value === SEED) ? SEED : nodes[0]?.n.value);
  $("#explore").innerHTML = `<div class="explore">
    <div class="bar"><input type="search" id="find" list="nodes" placeholder="Start from a node" aria-label="Start from a node">
      <datalist id="nodes">${nodes.map((b) => `<option value="${esc(b.l.value)}">`).join("")}</datalist>
      <label><input type="checkbox" id="inf" checked> Inferred edges</label>
      ${others.map((o) => `<label><input type="checkbox" id="both"> Beside ${esc(o.title)}</label>`).join("")}
      <span class="status">Click a node to expand it.</span></div>
    <div class="panes" id="panes"><div class="pane"><div class="canvas" id="cy0"></div><div class="info" id="info0"></div></div></div>
    <div class="legend">${CATEGORIES.map(([k, , name]) => `<span><i style="background:var(--c-${k})"></i>${esc(name)}</span>`).join("")}
      <span><i style="background:var(--c-none)"></i>None of these</span><span><i class="edge"></i>asserted</span><span><i class="edge dashed"></i>inferred</span></div></div>`;
  const panes = [new Explorer($("#cy0"), $("#info0"), a)];
  let twin = null;
  // Beside the other graph, expanding a node in one expands it in the other where it exists.
  const sync = (from) => (iri) => {
    for (const p of panes) if (p !== from && p.has(iri)) { p.expand(iri); p.focus(iri); }
  };
  panes[0].onExpand = sync(panes[0]);
  panes[0].start(seed);
  const name = new Map(nodes.map((b) => [b.l.value, b.n.value]));
  $("#find").addEventListener("change", (e) => {
    const iri = name.get(e.target.value);
    if (iri) { history.replaceState(null, "", `#/${a.id}@diagram/${encodeURIComponent(iri)}`); for (const p of panes) if (p.has(iri)) p.start(iri); }
  });
  $("#inf").addEventListener("change", (e) => {
    for (const p of panes) {
      const open = [...p.expanded];
      p.inferred = e.target.checked;
      p.cy.elements().remove();
      p.expanded.clear();
      for (const iri of open) p.expand(iri);
      p.focus(p.root);
    }
  });
  $("#both")?.addEventListener("change", (e) => {
    if (e.target.checked) {
      $("#panes").classList.add("two");
      $("#panes").insertAdjacentHTML("beforeend", `<div class="pane"><h3>${link(others[0].id)}</h3><div class="canvas" id="cy1"></div><div class="info" id="info1"></div></div>`);
      $("#panes .pane").insertAdjacentHTML("afterbegin", `<h3>${esc(a.title)}</h3>`);
      twin = new Explorer($("#cy1"), $("#info1"), others[0]);
      twin.onExpand = sync(twin);
      twin.inferred = panes[0].inferred;
      twin.root = panes[0].root;
      panes.push(twin);
      panes[0].cy.resize();
      panes[0].layout();
      for (const iri of panes[0].expanded) if (twin.has(iri)) twin.expand(iri);
      if (twin.has(twin.root)) twin.focus(twin.root);
      else $("#info1").innerHTML = `<p class="empty">${esc(nameOf(twin.root))} is not in this graph.</p>`;
    } else {
      panes.pop();
      twin.cy.destroy();
      $("#panes").classList.remove("two");
      $("#panes").lastElementChild.remove();
      $("#panes .pane h3")?.remove();
      panes[0].cy.resize();
      panes[0].layout();
    }
  });
}

const VIEWS = {
  records: {
    async overview(a, body) {
      body.innerHTML = `<table><thead><tr><th>Table</th><th>One row is</th><th class="num">Rows</th><th class="num">Columns</th></tr></thead><tbody>
        ${a.tables.map((t) => `<tr><td><a href="#/table/${t.name}" class="mono">${esc(t.name)}</a></td><td>${esc(t.definition)}</td><td class="num">${t.rows.length}</td><td class="num">${t.columns.length}</td></tr>`).join("")}</tbody></table>
        <p class="status">Also <a href="#/${a.id}@rdf">as RDF</a>: ${num(a.stats.triples)} triples, one node per row and one property per column.</p>
        <h2>Events</h2>${md(scenario(a.story), "studies/bulk-fuel/README.md")}`;
    },
    rdf: graphView,
  },

  table: {
    async rows(a, body) {
      const t = a.table;
      body.innerHTML = `<div class="scroll"><table class="grid"><thead><tr>${t.columns.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>
        ${t.rows.map((r) => `<tr>${r.map((v) => `<td title="${esc(v)}">${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
    },
    // Each column, and what the table's YARRRML mapping makes of it in RDF.
    async columns(a, body) {
      const t = a.table;
      const by = new Map();
      for (const f of t.fields) for (const c of f.columns) push(by, c, f);
      body.innerHTML = `<table><thead><tr><th>Column</th><th>Example</th><th>Becomes</th><th>Holds</th></tr></thead><tbody>
        ${t.columns.map((c, i) => (by.get(c) || [{}]).map((f, j) => `<tr><td class="mono">${j ? "" : esc(c)}</td><td>${j ? "" : esc(t.rows[0]?.[i] ?? "")}</td>
          <td class="mono">${esc(f.property ?? "")}</td><td class="status">${esc(f.kind ?? "")}</td></tr>`).join("")).join("")}</tbody></table>`;
    },
    // From the file to the rules that read it: the table, its mapping, its nodes, then each graph's rules.
    async lineage(a, body) {
      const t = a.table, records = assets[a.records];
      const reading = rulesReading(t);
      const rowClass = records.contents.find((c) => c.iri === t.rowClass);
      body.innerHTML = `<div class="chain">
        <div class="step"><span class="kind table">Table</span><a href="${a.url}" class="mono">${esc(t.name)}.csv</a><span class="status">${t.rows.length} rows</span></div>
        <div class="how"><span>→</span><a href="${REPO}/blob/main/${t.mappingPath}">YARRRML</a></div>
        <div class="step"><span class="kind records">As RDF</span><a href="${classHref(records, t.rowClass)}">${esc(rowClass?.label || shorten(t.rowClass))}</a><span class="status">${rowClass?.asserted ?? 0} nodes</span></div>
        <div class="how"><span>→</span>read by rules</div>
        <div class="step">${reading.map((x) => `<span>${link(x.graph.id)} <span class="status">${x.rules.length} rules</span></span>`).join("")}</div>
      </div>
      ${reading.map((x) => `<h2>${link(x.graph.id)}</h2>${x.rules.length ? `<ol class="rules">${x.rules.map((r) => `<li><a class="rule-head" href="#/${x.graph.id}@lineage/${r.id}"><span class="mono n">${r.id}</span><span class="t">${esc(r.title)}</span><span class="count">${num(r.triples)} triple${r.triples === 1 ? "" : "s"}</span></a></li>`).join("")}</ol>` : `<p class="empty">No rule reads this table.</p>`}`).join("")}
      <h2>YARRRML</h2><p class="status"><a href="${REPO}/blob/main/${t.mappingPath}">${esc(t.mappingPath)}</a></p><pre class="code">${esc(t.mapping)}</pre>`;
    },
  },

  graph: {
    classes: graphView,
    diagram: diagramView,
    // How the graph was made: the chain from the tables to the inferences, then each rule.
    async lineage(a, body, item) {
      const records = assets[a.upstream.find((id) => assets[id].type === "records")];
      const step = (kind, title, sub, href) => `<div class="step"><span class="kind ${kind}">${kind === "inferred" ? "Inferred" : KIND[kind]}</span>
        ${href ? `<a href="${href}">${esc(title)}</a>` : `<b>${esc(title)}</b>`}<span class="status">${sub}</span></div>`;
      const how = (text) => `<div class="how"><span>→</span>${text}</div>`;
      body.innerHTML = `<div class="chain">
        ${step("records", records.title, `${records.stats.tables} tables, ${records.stats.rows} rows`, `#/${records.id}`)}
        ${how("YARRRML, a table at a time")}
        ${step("records", "As RDF", `${num(records.stats.triples)} triples`, `#/${records.id}@rdf`)}
        ${how(`${a.rules.length} SPARQL rules`)}
        ${step("graph", a.title, `${num(a.stats.asserted)} triples asserted`, `#/${a.id}@classes`)}
        ${how("OWL 2 RL, with BFO, IOF Core, SCRO, and SCO")}
        ${step("inferred", "Inferences", `${num(a.stats.inferred)} triples`, `#/${a.id}@classes`)}
      </div>
      <h2>Rules</h2><p class="status">Each rule is a SPARQL CONSTRUCT over the records' RDF. They run independently and their output is merged.</p>
        <ol class="rules">${a.rules.map((r) => `<li id="rule-${r.id}" class="${r.id === item ? "open" : ""}">
          <a class="rule-head" href="#/${a.id}@lineage${r.id === item ? "" : `/${r.id}`}"><span class="mono n">${r.id}</span><span class="t">${esc(r.title)}</span><span class="count">${num(r.triples)} triple${r.triples === 1 ? "" : "s"}</span></a>
          ${r.id === item ? `<div class="rule-body">${md(r.comment.replace(/\n(?!\n)/g, " "))}
            <h3>Query <a class="status" href="${REPO}/blob/main/${r.path}">${esc(r.path)}</a></h3><pre class="code">${esc(r.query.replace(/^(#.*\n)+\n?/, ""))}</pre>
            <h3>Triples made${r.sample.length < r.triples ? ` <span class="status">${r.sample.length} of ${num(r.triples)}</span>` : ""}</h3><div id="made"><p class="status">Loading…</p></div></div>` : ""}
        </li>`).join("")}</ol>`;
      const r = a.rules.find((x) => x.id === item);
      if (r) {
        $(`#rule-${r.id}`).scrollIntoView({block: "nearest"});
        await data();
        $("#made").innerHTML = tripleTable(r.sample.map(ntTriple).filter(Boolean).map(([s, p, o]) => ({s, p, o})));
      }
    },
    graph: graphView,
  },

};

// ------------------------------------------------------------------ overview

// A Markdown table without one of its columns.
function withoutColumn(markdown, name) {
  return markdown.split("\n").reduce((out, line, i, lines) => {
    if (!line.startsWith("|")) return out.concat(line);
    const header = lines.slice(0, i + 1).reverse().find((l, k, rev) => l.startsWith("|") && !rev[k + 1]?.startsWith("|"));
    const at = header.split("|").map((c) => c.trim()).indexOf(name);
    const cells = line.split("|");
    if (at > 0) cells.splice(at, 1);
    return out.concat(cells.join("|"));
  }, []).join("\n");
}

// The ten events, as the study's README tells them, without what only matters in the repository:
// the column that names each event's traceability case, and how the events came to be numbered.
function scenario(story) {
  return withoutColumn(story, "Case")
    .replace(/, built so each traceability case occurs once\./, ".")
    .replace(/\s*Event 10 was\s+added later[^;]*;[^.]*\./, "");
}

// What one row of a table is, in a phrase: the definition up to its first colon or citation.
const phrase = (definition) => {
  const head = definition.split(/:\s| \(/)[0];
  return (head.length > 90 ? head.split(", ")[0] : head).replace(/\.$/, "");
};

// The overview: what this is, the scenario, the records that write it down, the two graphs lifted
// from them, and the questions asked of the graphs.
function home() {
  const records = of("records")[0], graphs = of("graph"), questions = of("question");
  const [bfo, core, scro] = of("ontology");
  page(`<h1>Following the Fuel</h1>
    <div class="prose">
      <p>The data behind the case study in <i>Following the Fuel</i>. We wrote DoD bulk fuel records for ten events,
        kept them as tables, and lifted the tables into two graphs in the terms of ${link(scro.id)}, a supply chain
        ontology that builds on ${link(bfo.id)} through ${link(core.id)}.</p>
    </div>

    <h2>The scenario</h2>
    ${md(scenario(records.story), "studies/bulk-fuel/README.md")}

    <h2>The records</h2>
    <div class="prose"><p>Each event is written down the way the DoD's manuals say it would be, in ${records.stats.tables} tables
      with ${records.stats.rows} rows. Every row cites the manual section it follows. The values are invented.</p></div>
    <table><thead><tr><th>Table</th><th>One row is</th><th class="num">Rows</th></tr></thead><tbody>
      ${records.tables.map((t) => `<tr><td><a href="#/table/${t.name}" class="mono">${esc(t.name)}</a></td><td>${esc(phrase(t.definition))}</td><td class="num">${t.rows.length}</td></tr>`).join("")}</tbody></table>

    <h2>Two graphs</h2>
    <div class="prose"><p>YARRRML turns each table into RDF as it stands, one node per row and one property per column:
      <a href="#/${records.id}@rdf">${num(records.stats.triples)} triples</a>. Rules, written in SPARQL, then lift that RDF into
      SCRO's terms, and two sets of rules make two graphs from the same records. A reasoner infers what follows from BFO,
      IOF Core, and SCRO.</p></div>
    <table><thead><tr><th>Graph</th><th></th><th class="num">Rules</th><th class="num">Asserted</th><th class="num">Inferred</th></tr></thead><tbody>
      ${graphs.map((g) => `<tr><td>${link(g.id)}</td><td>${esc(g.contrast)}</td><td class="num"><a href="#/${g.id}@lineage">${g.rules.length}</a></td>
        <td class="num">${num(g.stats.asserted)}</td><td class="num inferred-num">${num(g.stats.inferred)}</td></tr>`).join("")}</tbody></table>

    <h2>Questions</h2>
    <div class="prose"><p>Competency questions, each a SPARQL query run against a graph.</p></div>
    <table><thead><tr><th></th><th>Question</th><th>Asked of</th></tr></thead><tbody>
      ${questions.map((q) => `<tr><td class="nowrap"><a class="mono" href="${questionHref(q)}">${esc(q.title)}</a></td><td>${esc(q.summary)}</td>
        <td class="nowrap">${q.queries.map((x) => link(x.graph)).join(", ")}</td></tr>`).join("")}</tbody></table>

    <p class="status foot">Dataset: <a href="data/${cat.dataset}">${esc(cat.dataset)}</a>, N-Quads, one named graph per graph · ${esc(cat.built)} · <a href="${REPO}">GitHub</a></p>`);
}

// ------------------------------------------------------------------ thing & class

async function thing(iri) {
  if (layerOf.has(iri)) { location.replace(`#/class/${encodeURIComponent(iri)}`); return; }
  page(`<div class="crumbs"><span class="kind">Node</span></div><h1 id="t">${esc(iri)}</h1>
    <div class="meta"><span class="iri">${esc(iri)}</span></div><div class="tabs"></div>${pending("cmp")}`);
  await data();
  $("#t").textContent = nameOf(iri);
  const out = select(`SELECT ?g ?p ?o WHERE { GRAPH ?g { <${iri}> ?p ?o } } ORDER BY ?p ?o`);
  const inc = select(`SELECT ?g ?s ?p WHERE { GRAPH ?g { ?s ?p <${iri}> } } ORDER BY ?p ?s LIMIT 300`);
  const columns = new Map();
  for (const [rows, dir] of [[out, "out"], [inc, "in"]]) {
    for (const b of rows) {
      const where = graphOf.get(b.g.value);
      if (!where || where.asset.type === "ontology") continue;
      const col = columns.get(where.asset.id) ?? {asset: where.asset, out: [], in: []};
      col[dir].push({...b, inferred: where.inferred});
      columns.set(where.asset.id, col);
    }
  }
  if (!columns.size) { $("#cmp").innerHTML = `<p class="empty">Not in the records or either graph.</p>`; return; }
  for (const col of columns.values()) for (const dir of ["out", "in"]) col[dir].sort((x, y) => x.inferred - y.inferred);
  const cols = [...columns.values()].sort((x, y) => (y.asset.type === "records") - (x.asset.type === "records"));
  $("#cmp").innerHTML = `<p class="status"><span style="color:var(--inferred)">Inferred</span> triples in green.</p><div class="compare">
    ${cols.map((c) => `<div><h3><span class="kind ${c.asset.type}">${KIND[c.asset.type]}</span><br>${link(c.asset.id)}${c.asset.type === "graph" ? ` <a class="status" href="#/${c.asset.id}@diagram/${encodeURIComponent(iri)}">diagram</a>` : ""}</h3>
      <table><tbody>${c.out.filter((r) => r.p.value !== `${RDFS}label`).map((r) => `<tr class="${r.inferred ? "inferred" : ""}"><td>${term(r.p)}</td><td>${term(r.o)}</td></tr>`).join("")}</tbody></table>
      ${c.in.length ? `<h3>Incoming</h3><table><tbody>${c.in.map((r) => `<tr class="${r.inferred ? "inferred" : ""}"><td>${term(r.s)}</td><td>${term(r.p)}</td></tr>`).join("")}</tbody></table>` : ""}</div>`).join("")}</div>`;
}

async function klass(iri) {
  const layer = layerOf.get(iri);
  page(`<div class="crumbs"><span class="kind ontology">Class</span></div><h1 id="t">${esc(iri)}</h1><p class="lede" id="def"></p>
    <div class="meta">${layer ? `<span>Defined in ${link(layer.id)}</span>` : ""}<span class="iri">${esc(iri)}</span></div><div class="tabs"></div>${pending("cls")}`);
  await data();
  $("#t").textContent = nameOf(iri);
  const def = select(`SELECT ?d WHERE { GRAPH ?g { <${iri}> ?p ?d FILTER (?p IN (<http://www.w3.org/2004/02/skos/core#definition>, <https://spec.industrialontologies.org/ontology/annotation/naturalLanguageDefinition>)) } } LIMIT 1`);
  // Ancestors, most specific first: an ancestor with more ancestors of its own is closer.
  const up = select(`SELECT ?a (COUNT(DISTINCT ?b) AS ?depth) WHERE { GRAPH ?g { <${iri}> <${RDFS}subClassOf>+ ?a FILTER (isIRI(?a) && ?a != <${OWL}Thing> && ?a != <${iri}>) OPTIONAL { ?a <${RDFS}subClassOf>+ ?b } } } GROUP BY ?a ORDER BY DESC(?depth)`).map((b) => b.a.value);
  const counts = select(`SELECT ?g (COUNT(DISTINCT ?x) AS ?n) WHERE { GRAPH ?g { ?x a <${iri}> } } GROUP BY ?g`);
  const rows = new Map(of("graph").map((m) => [m.id, {asset: m, asserted: 0, inferred: 0}]));
  for (const b of counts) {
    const where = graphOf.get(b.g.value);
    if (where?.asset.type === "graph") rows.get(where.asset.id)[where.inferred ? "inferred" : "asserted"] = Number(b.n.value);
  }
  const things = select(`SELECT DISTINCT ?x WHERE { GRAPH ?g { ?x a <${iri}> } FILTER isIRI(?x) } ORDER BY ?x LIMIT 200`)
    .filter((b) => !layerOf.has(b.x.value));
  $("#def").textContent = def[0]?.d.value ?? "";
  $("#cls").innerHTML = `
    ${up.length ? `<h2>Superclasses</h2><table><tbody>${up.map((c) => `<tr><td>${classLink(c)}</td><td class="status">${esc(layerOf.get(c)?.title ?? "")}</td></tr>`).join("")}</tbody></table>` : ""}
    <h2>Instances</h2><table><thead><tr><th>Graph</th><th class="num">Asserted</th><th class="num">Inferred</th></tr></thead><tbody>
    ${[...rows.values()].map((r) => `<tr><td>${link(r.asset.id)}</td><td class="num">${r.asserted}</td><td class="num inferred-num">${r.inferred}</td></tr>`).join("")}</tbody></table>
    ${things.length ? `<p>${things.map((b) => term(b.x)).join(" · ")}</p>` : ""}`;
}

// ------------------------------------------------------------------ query console

let yasqe, yasr;

// What the console opens with: a competency question, an example, a starter query scoped to a graph
// or a table, or a blank query over everything.
function opening(name) {
  const q = assets[`question/${name}`];
  if (q) {
    const graph = assets[q.queries[0].graph];
    return {kind: "Question", title: `<span class="mono">${esc(q.title)}</span> ${esc(q.summary)}`,
      intro: md(q.page, q.path), meta: `<span>Runs on ${link(graph.id)}</span><a href="${REPO}/blob/main/${q.queries[0].path}">${esc(q.queries[0].path)}</a>`,
      query: q.queries[0].query};
  }
  const e = cat.examples.find((x) => x.id === name);
  if (e) return {kind: "Example", title: esc(e.title), intro: e.note ? `<p class="lede">${esc(e.note)}</p>` : "", meta: "", query: e.query};
  const a = assets[name];
  const prefixes = "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\n";
  if (a?.type === "graph") {
    return {kind: "Query", title: `Query ${esc(a.title)}`, intro: "", meta: `<span>On ${link(a.id)}, with its inferences</span>`,
      query: `${prefixes}SELECT ?node ?property ?value\nFROM <${a.graph}>\nFROM <${a.inferredGraph}>\nWHERE {\n  ?node ?property ?value .\n}\nLIMIT 100\n`};
  }
  if (a?.type === "table") {
    const records = assets[a.records];
    return {kind: "Query", title: `Query <span class="mono">${esc(a.title)}</span>`, intro: "", meta: `<span>On ${link(records.id)} as RDF</span>`,
      query: `${prefixes}SELECT ?row ?column ?value\nFROM <${records.graph}>\nWHERE {\n  ?row a <${a.table.rowClass}> ;\n    ?column ?value .\n}\nORDER BY ?row ?column\n`};
  }
  return {kind: "Query", title: "New query", intro: `<p class="lede">Runs over every graph unless it names one with <span class="mono">FROM</span> or <span class="mono">GRAPH</span>.</p>`,
    meta: "", query: sessionStorage.getItem("console") || cat.examples[0].query};
}

async function consolePage(name) {
  const o = opening(name);
  sessionStorage.removeItem("console");
  page(`<div class="crumbs"><span class="kind ${o.kind === "Question" ? "question" : ""}">${o.kind}</span></div><h1>${o.title}</h1>
    ${o.intro}${o.meta ? `<div class="meta">${o.meta}</div>` : ""}<div class="tabs"></div>
    <div class="console"><div id="editor"></div><div class="bar"><button class="run" id="run">Run</button><span class="status" id="st"></span></div><div id="results"></div></div>`);
  yasqe = new Yasgui.Yasqe($("#editor"), {persistenceId: null, showQueryButton: false, createShareableLink: null, resizeable: false});
  yasr = new Yasgui.Yasr($("#results"), {persistenceId: null, prefixes: cat.prefixes});
  // Simple view: a literal shows as its value, not as "19"^^<…#integer>.
  yasr.config.plugins.table.dynamicConfig = {...yasr.config.plugins.table.dynamicConfig, compact: true};
  yasqe.setValue(o.query);
  const run = async () => {
    $("#st").textContent = "Loading…";
    await data();
    try {
      const type = (yasqe.getQueryType() || "SELECT").toUpperCase();
      const contentType = type === "CONSTRUCT" || type === "DESCRIBE" ? "text/turtle" : "application/sparql-results+json";
      const started = performance.now();
      const sparql = yasqe.getValue();
      const options = {results_format: contentType};
      if (!/^\s*FROM\s/im.test(sparql)) options.use_default_graph_as_union = true;
      const result = store.query(sparql, options);
      yasr.setResponse({data: result, contentType, status: 200, executionTime: performance.now() - started});
      $("#st").textContent = `${Math.round(performance.now() - started)} ms`;
    } catch (error) {
      $("#st").textContent = String(error.message || error);
    }
  };
  $("#run").addEventListener("click", run);
  yasqe.on("query", run);
  run();
}

// ------------------------------------------------------------------ router

async function route() {
  const hash = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
  renderNav();
  if (!hash) return home();
  if (hash === "query" || hash.startsWith("query@")) return consolePage(hash.split("@")[1]);
  if (hash.startsWith("question/")) { location.replace(`#/query@${hash.slice(9)}`); return; }
  if (hash.startsWith("thing/")) return thing(hash.slice(6));
  if (hash.startsWith("class/")) return klass(hash.slice(6));
  const [id, rest = ""] = hash.split("@");
  const cut = rest.indexOf("/");
  const [tab, item] = cut < 0 ? [rest, undefined] : [rest.slice(0, cut), rest.slice(cut + 1)];
  if (assets[id]?.type === "ontology") { location.replace(assets[id].url); return; }
  if (assets[id]) return assetPage(assets[id], tab, item);
  page(`<h1>Not found</h1><p class="empty">No asset ${esc(id)}.</p><p><a href="#/">Overview</a></p>`);
}

async function check() {
  await data();
  const checks = [];
  for (const a of of("question")) {
    for (const q of a.queries) {
      const entry = {question: a.id, graph: q.graph};
      try { entry.rows = select(q.query).length; } catch (e) { entry.error = String(e.message || e); }
      checks.push(entry);
    }
  }
  for (const e of cat.examples) {
    const entry = {example: e.id};
    try { entry.rows = select(e.query).length; } catch (err) { entry.error = String(err.message || err); }
    checks.push(entry);
  }
  document.title = `check: ${checks.filter((c) => c.rows > 0).length}/${checks.length} queries returned rows`;
  await fetch("check-report", {method: "POST", body: JSON.stringify({checks, quads: store.size})}).catch(() => {});
}

await loadCatalog();
for (const a of Object.values(assets)) {
  if (a.path) byPath.set(a.path, a);
  if (a.type === "graph") byPath.set(`${a.path}/README.md`, a);
}
// The study's pages that aren't assets open on the overview.
for (const path of ["studies/bulk-fuel/README.md", "studies/bulk-fuel/questions/README.md"]) byPath.set(path, {id: ""});
byPath.set("data/sources/fuel_records", of("records")[0]);
addEventListener("hashchange", route);
await route();
if (CHECK) check();
