// Search, mind map, flashcards and sketchnotes for DIO itself, from the generated spec/knowledge.json.
// Text from the file is only ever set as text, never as HTML.

const terms = (words) => (words.match(/"[^"]*"|[^\s"]+/g) || []).map((t) => t.replace(/"/g, "").trim().toLowerCase()).filter(Boolean);

/** Sections holding every word; "quoted words" must stand together. Heading matches come first. */
export function findSections(sections, words) {
  const wanted = terms(words);
  if (!wanted.length) return [];
  const has = (text) => wanted.every((t) => text.toLowerCase().includes(t));
  const some = (s) => wanted.some((t) => s.heading.toLowerCase().includes(t));
  return sections
    .filter((s) => has(`${s.heading}\n${s.body}`))
    .sort((a, b) => has(b.heading) - has(a.heading) || some(b) - some(a));
}

export function snippet(body, words) {
  const flat = body.replace(/[|`*]|-{3,}/g, " ").replace(/\s+/g, " ").trim(); // without table and emphasis marks
  const first = Math.max(0, flat.toLowerCase().indexOf(terms(words)[0] ?? ""));
  const start = first > 60 ? flat.indexOf(" ", first - 60) + 1 : 0;
  return (start ? "… " : "") + flat.slice(start, start + 180);
}

/** The cards left after answering the first one. */
export function nextQueue(queue, knewIt) {
  const [first, ...rest] = queue;
  return knewIt ? rest : [...rest, first];
}

function el(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props || {});
  node.append(...children.filter(Boolean));
  return node;
}
const button = (label, onclick, className = "secondary") => el("button", { type: "button", className, onclick }, label);

let query = ""; // kept while the reader opens a result and comes back
function showSearch(area, data) {
  const box = el("input", { type: "search", value: query, placeholder: 'Words, or a "whole phrase"', ariaLabel: "Search DIO" });
  const results = el("div", { ariaLive: "polite" });
  const run = () => {
    query = box.value;
    const found = findSections(data.sections, query);
    if (!terms(query).length) {
      results.replaceChildren(el("p", { className: "muted" }, "Searches the handbook, steps, standards, profiles, templates and releases."));
      return;
    }
    results.replaceChildren(
      el("p", { className: "muted" }, found.length ? `${found.length} section${found.length === 1 ? "" : "s"}${found.length > 40 ? ", first 40 shown" : ""}` : "Nothing found. Try fewer words."),
      ...found.slice(0, 40).map((s) =>
        el("div", { className: "hit" }, el("a", { href: s.href }, s.heading), el("span", { className: "muted" }, s.file), el("p", {}, snippet(s.body, query)))),
    );
  };
  box.addEventListener("input", run);
  area.replaceChildren(box, results);
  run();
  box.focus({ preventScroll: true });
}

function branch(node, depth, openTo) {
  const kids = node.children?.length ? el("ul", { hidden: depth >= openTo }, ...node.children.map((c) => branch(c, depth + 1, openTo))) : null;
  const name = node.href ? el("a", { href: node.href }, node.label) : el("span", {}, node.label);
  let toggle = null;
  if (kids) {
    const draw = () => {
      toggle.textContent = kids.hidden ? `+${node.children.length}` : "−";
      toggle.ariaExpanded = String(!kids.hidden);
      toggle.ariaLabel = `${kids.hidden ? "Open" : "Close"} ${node.label}`;
    };
    toggle = button("", () => { kids.hidden = !kids.hidden; draw(); }, "toggle");
    draw();
  }
  return el("li", {}, el("div", { className: depth ? "node" : "node root" }, name, toggle), kids);
}

function showMap(area, data) {
  const pick = el("select", { ariaLabel: "Show" }, el("option", { value: "" }, "All of DIO"),
    ...data.map.children.flatMap((group) => group.children.map((c) => el("option", { value: c.label }, c.label))));
  const holder = el("div", { className: "map" });
  const chosen = () => data.map.children.flatMap((g) => g.children).find((c) => c.label === pick.value) ?? data.map;
  const draw = (openTo) => holder.replaceChildren(el("ul", {}, branch(chosen(), 0, openTo)));
  const usual = innerWidth < 700 ? 1 : 2; // on a phone, start with one level so the map fits
  pick.addEventListener("change", () => draw(usual));
  area.replaceChildren(el("div", { className: "tools" }, pick, button("Open all", () => draw(99)), button("Close all", () => draw(1))), holder);
  draw(usual);
}

const KNOWN = "dio-known-cards";
function showCards(area, data) {
  let known;
  try { known = new Set(JSON.parse(localStorage.getItem(KNOWN) || "[]")); } catch { known = new Set(); }
  const remember = () => { try { localStorage.setItem(KNOWN, JSON.stringify([...known])); } catch { /* storage is off: lasts until the page closes */ } };
  const decks = [...new Set(data.cards.map((c) => c.deck))];
  const pick = el("select", { ariaLabel: "Deck" }, el("option", { value: "" }, "All cards"), ...decks.map((d) => el("option", { value: d }, d)));
  const holder = el("div", {});
  let queue = [];
  const inDeck = () => data.cards.filter((c) => !pick.value || c.deck === pick.value);
  const start = () => { queue = inDeck().filter((c) => !known.has(c.id)); draw(); };
  const draw = () => {
    const all = inDeck();
    const progress = el("p", { className: "muted" }, `${all.filter((c) => known.has(c.id)).length} of ${all.length} known`);
    if (!queue.length) return holder.replaceChildren(progress, el("p", {}, "You know every card in this deck."));
    const card = queue[0];
    const answer = (knewIt) => {
      if (knewIt) { known.add(card.id); remember(); }
      queue = nextQueue(queue, knewIt);
      draw();
      holder.querySelector("button")?.focus();
    };
    const show = button("Show answer", () => {
      const yes = button("I knew it", () => answer(true), "");
      show.replaceWith(el("p", { className: "answer" }, card.answer),
        el("div", { className: "tools" }, yes, button("Ask me again", () => answer(false)), el("a", { href: card.href }, "Read more")));
      yes.focus();
    }, "");
    holder.replaceChildren(progress, el("div", { className: "flashcard" }, el("span", { className: "muted" }, card.deck), el("p", { className: "question" }, card.question), show));
  };
  pick.addEventListener("change", start);
  area.replaceChildren(el("div", { className: "tools" }, pick,
    button("Start again", () => { inDeck().forEach((c) => known.delete(c.id)); remember(); start(); })), holder);
  start();
}

function showSketchnotes(area, data) {
  area.replaceChildren(...data.sketchnotes.map((s) =>
    el("figure", { className: "sketchnote" }, el("a", { href: s.file, title: "Open at full size" }, el("img", { src: s.file, alt: `${s.title}. ${s.text}` })),
      el("figcaption", { className: "muted" }, s.text))));
}

const VIEWS = { search: ["Search", showSearch], map: ["Mind map", showMap], cards: ["Flashcards", showCards], sketchnote: ["Sketchnote", showSketchnotes] };

export function showExplore(content, data, view) {
  const current = VIEWS[view] ? view : "search";
  const tabs = Object.entries(VIEWS).filter(([name]) => name !== "sketchnote" || data.sketchnotes.length).map(([name, [label]]) => {
    const a = el("a", { href: `#/explore/${name}` }, label);
    if (name === current) a.setAttribute("aria-current", "page");
    return a;
  });
  const area = el("div", {});
  content.replaceChildren(el("div", { className: "explore" }, el("h1", {}, "Explore DIO"), el("nav", { className: "tabs", ariaLabel: "Explore" }, ...tabs), area));
  VIEWS[current][1](area, data);
}
