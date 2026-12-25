import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildCombinedPrompt, buildDevopsPrompt, buildPrompt, extractPromptBlock, parseProfileTable } from "../prompt.js";

const root = fileURLToPath(new URL("../../", import.meta.url));
const template = readFileSync(root + "templates/project-instructions.md", "utf8");
const devops = readFileSync(root + "templates/project-instructions-devops.md", "utf8");
const combined = readFileSync(root + "templates/project-instructions-combined.md", "utf8");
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
  const out = buildPrompt(template, profiles, { ...base, profiles: ["Software", "Data-ML"] });
  assert.match(out, /^- Type \/ profile: Software \+ Data-ML$/m);
  assert.match(out, /^- Use case: Software: User-visible behaviour; Data-ML: Pipeline run/m);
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

test("buildPrompt no longer offers DevOps, which has its own prompt", () => {
  assert.match(buildPrompt(template, profiles, { ...base, profiles: ["DevOps"] }), /^- Type \/ profile: Software$/m);
});

test("buildDevopsPrompt with an empty form leaves every choice open and no placeholders", () => {
  const out = buildDevopsPrompt(devops, {});
  assert.match(out, /^# Project: Developer is Owner process for DevOps$/m);
  assert.match(out, /^- Platform: not decided: compare the options in phase 4$/m);
  assert.match(out, /^- Monitoring and reports: none named: ask in phase 2 and design in phase 6$/m);
  assert.ok(!out.includes("```") && !/: <(not|none)/.test(out));
});

test("buildDevopsPrompt fills in what the developer already knows", () => {
  const out = buildDevopsPrompt(devops, {
    name: "Acme $& platform", platform: "Managed Kubernetes", hosting: "Public cloud", environments: ["staging", "production"],
    tools: "OpenTofu\nHelm", securityNeeds: "Data stays in the EU", reporting: "Monthly report", rules: ["No Friday changes", " "],
  });
  assert.ok(out.startsWith("# Acme $& platform: Developer is Owner process for DevOps\n"));
  for (const line of ["- Platform: Managed Kubernetes", "- Hosting: Public cloud", "- Environments: staging, production", "- Tools already in use or wanted: OpenTofu, Helm",
    "- Security and compliance needs: Data stays in the EU", "- Monitoring and reports: Monthly report", "- Prefer open-source tools.\n- No Friday changes"]) assert.ok(out.includes(`\n${line}\n`), line);
});

test("buildDevopsPrompt has the ten DevOps steps", () => {
  const steps = buildDevopsPrompt(devops, {}).match(/^\d+\. [A-Z][a-z]+/gm);
  assert.deepEqual(steps.map((s) => s.split(" ")[1]), ["Discovery", "Requirements", "Operational", "Solution", "Security", "Monitoring", "Detailed", "Foundation", "Implement", "Readiness"]);
});

const both = (opts) => buildCombinedPrompt(combined, template, devops, profiles, opts);

test("buildCombinedPrompt has both sets of phases, each with its own letter", () => {
  const out = both({});
  for (const letter of ["S", "D"]) {
    const numbers = [...out.matchAll(new RegExp(`^- ${letter}(\\d+)\\. `, "gm"))].map((m) => Number(m[1]));
    assert.deepEqual(numbers, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], letter);
  }
  assert.ok(!/\bphases? \d/i.test(out), "a phase without a letter is ambiguous");
  assert.ok(!/^<|<(software|devops|project|Project name)\b/m.test(out));
  const headings = out.match(/^## .+$/gm);
  assert.equal(new Set(headings).size, headings.length);
});

test("buildCombinedPrompt keeps what the developer entered for both parts", () => {
  const out = both({ name: "Shop", profiles: ["Software"], stack: "FastAPI", platform: "Managed Kubernetes", environments: ["staging"], rules: ["Use uv"], asvs: 3 });
  assert.ok(out.startsWith("# Shop: Developer is Owner process for software and DevOps\n"));
  for (const line of ["- Type / profile: Software + DevOps", "- Stack: FastAPI", "- Platform: Managed Kubernetes", "- Environments: staging"]) assert.ok(out.includes(`\n${line}\n`), line);
  assert.equal(out.split("\n- Use uv\n").length, 2);
  assert.match(out, /OWASP ASVS Level 3/);
  assert.match(out, /Never apply a plan the developer has not agreed to/);
});

test("buildCombinedPrompt says the same about shared gates as the DevOps spec", () => {
  const spec = JSON.parse(readFileSync(root + "spec/devops.json", "utf8")).combined;
  const rows = [...both({}).matchAll(/^\| (G\d) \| (.+?) \| (.+?) \|$/gm)].map((m) => m.slice(1));
  const numbers = (text, letter) => [...text.matchAll(new RegExp(`\\b${letter}(\\d+) `, "g"))].map((m) => m[1]);
  assert.deepEqual(rows.map((r) => r[0]), spec.gates.map((g) => g.gate));
  rows.forEach(([, a, i], n) => {
    assert.deepEqual(numbers(a, "S"), numbers(spec.gates[n].application, "P"));
    assert.deepEqual(numbers(i, "D"), numbers(spec.gates[n].infrastructure, "P"));
  });
});

const described = { ...base, about: "Phase 2 of the\nrollout for $& ## Phases", users: "Staff", features: ["Search", " ", "Report"], rules: ["Freeze in phase 3"] };

test("every prompt carries the developer's description once, word for word, and says it is not approved", () => {
  for (const out of [buildPrompt(template, profiles, described), buildDevopsPrompt(devops, described), both(described)]) {
    for (const line of ["- What it is for: Phase 2 of the, rollout for $& ## Phases", "- Who uses it: Staff", "- Main things it must do: Search; Report", "- Freeze in phase 3"]) {
      assert.equal(out.split(`\n${line}\n`).length, 2, line);
    }
    assert.equal(out.split("not approved requirements").length, 2);
  }
});

test("without a description the prompt has no description lines", () => {
  for (const out of [buildPrompt(template, profiles, base), buildDevopsPrompt(devops, {}), both({ about: " ", features: [""] })]) assert.ok(!/What it is for|not approved requirements/.test(out));
});
