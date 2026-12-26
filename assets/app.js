import { showExplore } from "./explore.js";
import { buildCombinedPrompt, buildDevopsPrompt, buildPrompt, slugify } from "./prompt.js";

const REPO = "https://github.com/mapax-io/developer-is-owner";
const content = document.getElementById("content");
const toc = document.getElementById("toc");
const cache = new Map();

const TEMPLATES = [
  ["templates/project-instructions.md", "Project instructions", "The software and data/ML prompt for your AI assistant (use the Prompt builder to fill it in)"],
  ["templates/project-instructions-devops.md", "Project instructions: DevOps", "The DevOps prompt for your AI assistant (use the Prompt builder to fill it in)"],
  ["templates/project-instructions-combined.md", "Project instructions: both", "How the Prompt builder joins the two for a project with software and infrastructure"],
  ["templates/docs/HISTORY.md", "HISTORY.md", "Numbered update history, newest first"],
  ["templates/docs/requirements.md", "requirements.md", "REQ-xxx, one testable statement each"],
  ["templates/docs/queries.md", "queries.md", "Q-xxx, append-only questions to stakeholders"],
  ["templates/docs/user-stories.md", "user-stories.md", "US-xxx with Given/When/Then"],
  ["templates/docs/use-cases.md", "use-cases.md", "UC-xxx with main, alternate and error flows"],
  ["templates/docs/data-design.md", "data-design.md", "Entities, CRUD matrix, other stores"],
  ["templates/docs/sequence/UC-000-template.md", "Sequence diagram", "One per use case"],
  ["templates/docs/class-diagram.md", "class-diagram.md", "Extracted classes and relations, diagram, method trace table"],
  ["templates/docs/traceability.md", "traceability.md", "REQ to commit matrix"],
  ["templates/docs/change-requests.md", "change-requests.md", "CR-xxx"],
  ["templates/docs/bugs.md", "bugs.md", "BUG-xxx"],
  ["templates/docs/releases.md", "releases.md", "Release notes"],
  ["templates/docs/sketchnotes/README.md", "Sketchnotes", "Optional one-page drawings, approved by the developer"],
  ["templates/docs/security/asvs-map.md", "ASVS map", "Security requirements"],
  ["templates/docs/security/threat-models/UC-000-template.md", "Threat model", "STRIDE per use case"],
  ["templates/docs/security/risk-register.md", "Risk register", "Risks with likelihood, impact and treatment"],
  ["templates/docs/security/compliance-matrix.md", "Compliance matrix", "Each control's status in this project"],
  ["templates/docs/security/suppliers.md", "Supplier register", "Third parties and AI tools"],
  ["templates/docs/security/incidents.md", "Incidents", "INC-xxx"],
  ["templates/docs/evidence/README.md", "Evidence pack", "What each release ships with"],
  ["templates/.github/pull_request_template.md", "Pull request template", "DIO checklist for every PR"],
];

const DEVOPS_TEMPLATES = [
  ["templates/devops/docs/discovery.md", "discovery.md", "What exists today, drawn and listed, and what limits us"],
  ["templates/devops/docs/scenarios.md", "scenarios.md", "UC-xxx: deploy, roll back, restore and the rest"],
  ["templates/devops/docs/decisions.md", "decisions.md", "ADR-xxx: options compared, chosen by the developer"],
  ["templates/devops/docs/architecture.md", "architecture.md", "Diagrams of cloud, platform, data and failover; environments, network, secrets"],
  ["templates/devops/docs/security/measures.md", "Security measures", "Access and trust boundaries, and each measure with its check"],
  ["templates/devops/docs/monitoring.md", "monitoring.md", "From signal to reader: targets, alerts, dashboards, reports"],
  ["templates/devops/docs/sequence/UC-000-scenario-template.md", "Sequence diagram", "Only for scenarios with a strict order, such as failover"],
  ["templates/devops/docs/module-design.md", "module-design.md", "Release pipeline, modules, dependencies and resources"],
  ["templates/devops/docs/runbooks.md", "runbooks.md", "Runbooks, routine changes and the operation log"],
  ["templates/devops/docs/traceability.md", "traceability.md", "REQ to commit matrix"],
];

const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

// Raw HTML in the markdown (e.g. "<role>" placeholders) is shown as text, never as HTML.
window.marked.use({
  renderer: {
    html(arg) {
      return escapeHtml(typeof arg === "string" ? arg : arg.text);
    },
  },
});

async function fetchText(path) {
  if (!cache.has(path)) {
    cache.set(
      path,
      fetch("/" + path).then((r) => {
        if (!r.ok) throw new Error(`${path}: ${r.status}`);
        return r.text();
      }),
    );
  }
  return cache.get(path);
}

function resolveLink(href, basePath) {
  if (!href || /^[a-z]+:/i.test(href) || href.startsWith("#")) return href;
  const dir = basePath.includes("/") ? basePath.slice(0, basePath.lastIndexOf("/") + 1) : "";
  const path = new URL(href, "https://x/" + dir).pathname.slice(1);
  if (path === "README.md") return "#/"; // Vercel never serves the root README.md, so the home page stands in for it
  if (path === "CONNECTOR.md") return "#/claude";
  if (path === "spec/steps.md") return "#/steps";
  if (path === "spec/devops-steps.md") return "#/steps/devops";
  if (path.endsWith(".md")) return "#/doc/" + path;
  if (path === "profiles/") return "#/profiles";
  if (path.startsWith("templates/")) return "#/templates";
  return `${REPO}/${path.endsWith("/") ? "tree" : "blob"}/main/${path}`;
}

let mermaidReady;
async function renderMermaid(root) {
  const blocks = root.querySelectorAll("pre > code.language-mermaid");
  if (!blocks.length) return;
  mermaidReady ??= import("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs").then((m) => {
    const dark = matchMedia("(prefers-color-scheme: dark)").matches;
    m.default.initialize({ startOnLoad: false, theme: dark ? "dark" : "neutral" });
    return m.default;
  });
  let mermaid;
  try {
    mermaid = await mermaidReady;
  } catch {
    mermaidReady = undefined; // diagrams stay as code blocks if the CDN is unreachable
    return;
  }
  const nodes = [];
  blocks.forEach((code) => {
    const div = document.createElement("div");
    div.className = "mermaid";
    div.textContent = code.textContent;
    code.parentElement.replaceWith(div);
    nodes.push(div);
  });
  await mermaid.run({ nodes });
}

function buildToc() {
  toc.replaceChildren();
  content.querySelectorAll("h2, h3").forEach((h) => {
    h.id ||= slugify(h.textContent);
    const a = document.createElement("a");
    a.href = "#" + location.hash.replace(/^#/, "").split("::")[0] + "::" + h.id;
    a.textContent = h.textContent;
    a.className = h.tagName.toLowerCase();
    toc.append(a);
  });
}

async function showMarkdown(path, { before = "" } = {}) {
  const md = await fetchText(path);
  const html = window.DOMPurify.sanitize(window.marked.parse(md));
  content.innerHTML = before + html;
  content.querySelectorAll("a[href]").forEach((a) => a.setAttribute("href", resolveLink(a.getAttribute("href"), path)));
  if (!["SDLC.md", "STANDARDS.md", "CONNECTOR.md"].includes(path) && !path.startsWith("profiles/")) {
    const note = document.createElement("p");
    note.className = "muted";
    note.innerHTML = `Source: <a href="${REPO}/blob/main/${escapeHtml(path)}">${escapeHtml(path)}</a>`;
    content.prepend(note);
  }
  buildToc();
  await renderMermaid(content);
}

function showTemplates() {
  toc.replaceChildren();
  const cards = (templates) =>
    templates.map(
      ([path, title, desc]) =>
        `<a class="card" href="#/doc/${escapeHtml(path)}"><strong>${escapeHtml(title)}</strong><span>${escapeHtml(desc)}</span></a>`,
    ).join("");
  content.innerHTML = `<h1>Templates</h1>
    <p class="lead">Copy <code>templates/docs/</code> into your project as <code>docs/</code>, and <code>templates/.github/</code> into <code>.github/</code>. Or <a href="${REPO}/archive/refs/heads/main.zip">download the repo</a>.</p>
    <div class="cards">${cards(TEMPLATES)}</div>
    <h2>DevOps projects</h2>
    <p>Copy <code>templates/devops/docs/</code> over <code>docs/</code> too, and delete <code>user-stories.md</code>, <code>use-cases.md</code>, <code>data-design.md</code>, <code>class-diagram.md</code> and <code>sequence/UC-000-template.md</code>. A project with both software and infrastructure keeps them. See the <a href="#/profiles/devops">DevOps profile</a>.</p>
    <div class="cards">${cards(DEVOPS_TEMPLATES)}</div>`;
}

const PROMPT_TEMPLATES = {
  software: ["templates/project-instructions.md", "profiles/README.md"],
  devops: ["templates/project-instructions-devops.md"],
  both: ["templates/project-instructions-combined.md", "templates/project-instructions.md", "templates/project-instructions-devops.md", "profiles/README.md"],
};
const PROMPT_BUILDERS = { software: buildPrompt, devops: buildDevopsPrompt, both: buildCombinedPrompt };
const PROMPT_LISTS = ["profile", "environments"]; // several checkboxes with one name

function readForm(form) {
  const values = {};
  for (const field of form.querySelectorAll("[name]")) {
    if (PROMPT_LISTS.includes(field.name)) (values[field.name] ??= []).push(...(field.checked ? [field.value] : []));
    else values[field.name] = field.type === "checkbox" ? field.checked : field.value;
  }
  return values;
}

function fillForm(form, values) {
  for (const field of form.querySelectorAll("[name]")) {
    const value = values[field.name];
    if (value === undefined) continue;
    if (PROMPT_LISTS.includes(field.name)) field.checked = value.includes(field.value);
    else if (field.type === "checkbox") field.checked = value;
    else field.value = value;
  }
}

/** kind: software, devops or both. Each keeps its own answers in the reader's browser. */
async function showPrompt(kind) {
  const templates = await Promise.all(PROMPT_TEMPLATES[kind].map(fetchText));
  toc.replaceChildren();
  content.replaceChildren(document.getElementById("prompt-view").content.cloneNode(true));
  content.querySelectorAll("[data-kinds]").forEach((part) => part.dataset.kinds.split(" ").includes(kind) || part.remove());
  content.querySelector(`[data-kind="${kind}"]`).setAttribute("aria-current", "page");
  const form = document.getElementById("prompt-form");
  const store = kind === "software" ? "dio-prompt" : `dio-prompt-${kind}`;
  const saved = JSON.parse(localStorage.getItem(store) || "{}");
  fillForm(form, { ...saved, profile: saved.profile ?? saved.profiles }); // "profiles" before v1.2.0
  const out = document.getElementById("prompt-out");
  const update = () => {
    const values = readForm(form);
    localStorage.setItem(store, JSON.stringify(values));
    out.textContent = PROMPT_BUILDERS[kind](...templates, { ...values, profiles: values.profile, features: values.features.split("\n"), rules: values.rules.split("\n") });
  };
  form.addEventListener("input", update);
  form.addEventListener("submit", (e) => e.preventDefault());
  update();

  const copy = document.getElementById("copy");
  copy.addEventListener("click", async () => {
    await navigator.clipboard.writeText(out.textContent);
    copy.textContent = "Copied";
    setTimeout(() => (copy.textContent = "Copy"), 1500);
  });
  document.getElementById("download").addEventListener("click", () => {
    const blob = new Blob([out.textContent], { type: "text/markdown" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "CLAUDE.md";
    a.click();
    URL.revokeObjectURL(a.href);
  });
}

const HOME_CARDS = `<div class="cards">
  <a class="card" href="#/claude"><strong>Create a prompt with Claude</strong><span>Add the connector, and Claude asks about your project and builds its prompt</span></a>
  <a class="card" href="#/handbook"><strong>Read the handbook</strong><span>Principles, gates, phases, update and change request methods, security controls</span></a>
  <a class="card" href="#/prompt"><strong>Build a prompt</strong><span>Instructions for your AI assistant, for a software or data / ML project</span></a>
  <a class="card" href="#/prompt/devops"><strong>Build a DevOps prompt</strong><span>Discovery, platform, security, monitoring and reports, then implementation</span></a>
  <a class="card" href="#/prompt/both"><strong>Build a combined prompt</strong><span>One project with an application and the infrastructure it runs on</span></a>
  <a class="card" href="#/explore"><strong>Explore</strong><span>Search everything, see how DIO connects on a mind map, learn it with flashcards, or see it on one page</span></a>
  <a class="card" href="#/steps"><strong>Steps for AI models</strong><span>Every phase with its inputs, outputs, exit checks and the standards that apply; also as spec/dio.json and llms.txt</span></a>
  <a class="card" href="#/standards"><strong>Standards</strong><span>ISO 27001, SOC 2, OWASP, NIST SSDF, SLSA and more, mapped to gates</span></a>
  <a class="card" href="#/profiles"><strong>Profiles</strong><span>Software, DevOps / infrastructure, data / ML</span></a>
  <a class="card" href="#/templates"><strong>Templates</strong><span>The docs/ folder, PR template and CI checks</span></a>
</div>`;

// The version comes from the spec, so the site never shows another one. Without it the page still works.
async function versionText() {
  try {
    const { version, update } = JSON.parse(await fetchText("spec/dio.json"));
    return { version, update };
  } catch {
    return null;
  }
}

async function showVersion() {
  const v = await versionText();
  if (!v) return;
  const link = document.getElementById("version");
  link.textContent = v.version;
  link.hidden = false;
}

// The home page is built here, not read from README.md: Vercel's static hosting
// never serves a root README.md (it is on its STATIC_EXCLUDED_FILES list).
async function showHome() {
  const version = await versionText();
  toc.replaceChildren();
  content.innerHTML = `<h1>Developer is Owner</h1>
    <p class="lead">A design-first, test-first, fully traceable lifecycle for building with an AI assistant, where the developer owns every decision and the AI drafts and implements only what the developer has approved.</p>
    <p>The same gates, numbering, history and change control work for software, data and ML, and DevOps projects. DevOps projects have <a href="#/profiles/devops">their own ten steps</a>, and a project with both can combine them.</p>
    ${HOME_CARDS}
    <h2>Adopt it in a project</h2>
    <ol>
      <li>Build your project's prompt <a href="#/claude">with Claude</a> or in the <a href="#/prompt">Prompt builder</a>, and paste it into your AI assistant's instructions, or save it as <code>CLAUDE.md</code>.</li>
      <li>Copy the <a href="#/templates">templates</a> into your project: <code>templates/docs/</code> becomes <code>docs/</code>, and for a DevOps project <code>templates/devops/docs/</code> goes over it. Copy <code>tools/dio_check.py</code>, <code>tools/dio_knowledge.py</code> and <code>tools/dio_view.html</code> into <code>tools/</code>.</li>
      <li>Make the first commit <code>#1 [DESIGN] Adopt Developer is Owner</code> with history entry <code>U-001</code>.</li>
      <li>Start Phase 1 of the <a href="#/handbook">handbook</a>: requirements.</li>
    </ol>
    ${version ? `<p class="muted">Version ${escapeHtml(version.version)} · ${escapeHtml(version.update)} · <a href="#/doc/RELEASES.md">Releases</a></p>` : ""}
    <p class="muted">Source, history and license: <a href="${REPO}">${REPO.replace("https://", "")}</a></p>`;
}

async function route() {
  const [routePart, anchor] = location.hash.replace(/^#\/?/, "").split("::");
  const [section, ...rest] = routePart.split("/");
  document.querySelectorAll("[data-nav]").forEach((a) => a.classList.toggle("active", a.dataset.nav === section));
  content.classList.toggle("wide", section === "explore" && ["map", "sketchnote"].includes(rest[0]));
  try {
    if (section === "handbook") await showMarkdown("SDLC.md");
    else if (section === "profiles") await showMarkdown(rest.length ? `profiles/${rest.join("/")}.md` : "profiles/README.md");
    else if (section === "standards") await showMarkdown("STANDARDS.md");
    else if (section === "steps") await showMarkdown(rest[0] === "devops" ? "spec/devops-steps.md" : "spec/steps.md");
    else if (section === "templates") showTemplates();
    else if (section === "claude") await showMarkdown("CONNECTOR.md");
    else if (section === "explore") {
      const data = JSON.parse(await fetchText("spec/knowledge.json"));
      toc.replaceChildren();
      showExplore(content, data, rest[0]);
    }
    else if (section === "prompt") await showPrompt(rest[0] in PROMPT_BUILDERS ? rest[0] : "software");
    else if (section === "doc" && rest.length) await showMarkdown(rest.join("/"));
    else await showHome();
  } catch (err) {
    content.innerHTML = `<h1>Not found</h1><p class="muted">${escapeHtml(err.message)}</p>`;
    toc.replaceChildren();
  }
  const target = anchor && document.getElementById(anchor);
  if (target) target.scrollIntoView();
  else if (!anchor) window.scrollTo(0, 0);
}

addEventListener("hashchange", route);
showVersion();
route();
