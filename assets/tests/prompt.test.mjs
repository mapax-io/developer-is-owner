import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildPrompt, extractPromptBlock, parseProfileTable } from "../prompt.js";

const root = fileURLToPath(new URL("../../", import.meta.url));
const template = readFileSync(root + "templates/project-instructions.md", "utf8");
const profiles = readFileSync(root + "profiles/README.md", "utf8");
const base = { name: "Acme", profiles: ["Software"], stack: "FastAPI\nPostgres", rules: [], asvs: 2, security: true };

test("extractPromptBlock returns only the fenced prompt", () => {
  const block = extractPromptBlock(template);
  assert.ok(block.startsWith("# <Project name>: Developer is Owner process"));
  assert.ok(!block.includes("```"));
});

test("extractPromptBlock fails without a fence", () => {
  assert.throws(() => extractPromptBlock("no fence"));
});

test("parseProfileTable reads every artifact row", () => {
  const rows = parseProfileTable(profiles);
  assert.equal(rows.length, 10);
  assert.equal(rows[1].artifact, "Use case");
  assert.match(rows[1].DevOps, /Operational scenario/);
});

test("buildPrompt fills name, profile, stack and leaves no placeholders", () => {
  const out = buildPrompt(template, profiles, base);
  assert.match(out, /^# Acme: Developer is Owner process/);
  assert.match(out, /^- Type \/ profile: Software$/m);
  assert.match(out, /^- Stack: FastAPI, Postgres$/m);
  assert.match(out, /^- Use case: User-visible behaviour$/m);
  assert.match(out, /OWASP ASVS Level 2/);
  assert.ok(!out.includes("<Project name>") && !out.includes("<2>") && !out.includes("<Software |"));
});

test("buildPrompt with several profiles lists each per artifact", () => {
  const out = buildPrompt(template, profiles, { ...base, profiles: ["Software", "DevOps"] });
  assert.match(out, /^- Type \/ profile: Software \+ DevOps$/m);
  assert.match(out, /^- Use case: Software: User-visible behaviour; DevOps: Operational scenario/m);
});

test("buildPrompt adds extra rules and the ASVS level", () => {
  const out = buildPrompt(template, profiles, { ...base, rules: ["Use uv", " "], asvs: 3 });
  assert.match(out, /- Prefer open-source tools\.\n- Use uv\n/);
  assert.match(out, /OWASP ASVS Level 3/);
});

test("buildPrompt without security drops that section only", () => {
  const out = buildPrompt(template, profiles, { ...base, security: false });
  assert.ok(!out.includes("## Security and assurance"));
  assert.match(out, /## Change requests and bugs[\s\S]*## Before finishing any piece of work/);
  assert.match(out, /^- All tests pass\.$/m);
});

test("buildPrompt defaults an empty form to a usable prompt", () => {
  const out = buildPrompt(template, profiles, { profiles: [] });
  assert.match(out, /^# Project: Developer is Owner process/);
  assert.match(out, /^- Type \/ profile: Software$/m);
  assert.match(out, /^- Stack: to be decided in Phase 1$/m);
});

test("buildPrompt always includes the project knowledge commands", () => {
  for (const security of [true, false]) {
    const out = buildPrompt(template, profiles, { ...base, security });
    assert.match(out, /^## Project knowledge \(search, impact, gaps, mind map, flashcards, sketchnotes\)$/m);
    for (const command of ["search", "impact", "gaps", "map", "cards", "view"]) assert.ok(out.includes(`python tools/dio_knowledge.py ${command}`));
  }
});

test("buildPrompt names the DIO version from the spec", () => {
  const { version, update } = JSON.parse(readFileSync(root + "spec/dio.json", "utf8"));
  const out = buildPrompt(template, profiles, base);
  assert.ok(out.includes(`- DIO version: ${version} (${update.split(" · ")[0]}).`));
});
