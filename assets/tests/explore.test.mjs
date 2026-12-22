import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { findSections, nextQueue, snippet } from "../explore.js";
import { slugify } from "../prompt.js";

const root = fileURLToPath(new URL("../../", import.meta.url));
const data = JSON.parse(readFileSync(root + "spec/knowledge.json", "utf8"));
const sections = [
  { heading: "Backups", body: "Test the restore.", file: "a.md", href: "#/a" },
  { heading: "Release", body: "A tested restore and backups.", file: "b.md", href: "#/b" },
];

test("findSections needs every word and puts heading matches first", () => {
  assert.deepEqual(findSections(sections, "backups restore").map((s) => s.file), ["a.md", "b.md"]);
  assert.deepEqual(findSections(sections, "release backups").map((s) => s.file), ["b.md"]);
  assert.deepEqual(findSections([...sections].reverse(), "BACKUPS").map((s) => s.file), ["a.md", "b.md"]);
});

test("findSections keeps quoted words together", () => {
  assert.deepEqual(findSections(sections, '"tested restore"').map((s) => s.file), ["b.md"]);
});

test("findSections finds nothing for empty input", () => {
  for (const words of ["", "  ", '"', '""']) assert.deepEqual(findSections(sections, words), []);
});

test("findSections finds the handbook's own rules", () => {
  assert.ok(findSections(data.sections, "design freeze").some((s) => s.file === "SDLC.md"));
});

test("snippet shows the text around the first match", () => {
  const text = "x ".repeat(200) + "needle here";
  assert.match(snippet(text, "needle"), /needle here/);
  assert.ok(snippet(text, "needle").length < 200);
});

test("nextQueue drops a known card and asks an unknown one again last", () => {
  assert.deepEqual(nextQueue(["a", "b", "c"], true), ["b", "c"]);
  assert.deepEqual(nextQueue(["a", "b", "c"], false), ["b", "c", "a"]);
});

test("the site and the generator make the same heading anchors", () => {
  for (const s of data.sections.filter((x) => x.href.includes("::")))
    if (s.level <= 3) assert.equal(s.href.split("::")[1], slugify(s.heading));
});
