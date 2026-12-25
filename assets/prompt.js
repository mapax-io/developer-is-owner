// Builds a project's Developer is Owner prompt from the repo's own files.
// Software and data/ML: templates/project-instructions.md and profiles/README.md (the profile table).
// DevOps, which has its own steps: templates/project-instructions-devops.md alone.
// Both in one project: templates/project-instructions-combined.md, which names the sections to take from the other two.
// Pure functions, so the site and the tests use the same code.

export const PROFILES = ["Software", "Data-ML"]; // DevOps has its own prompt, buildDevopsPrompt
const PROFILE_COLUMNS = { Software: 1, DevOps: 2, "Data-ML": 3 };

/** Return the text inside the ```markdown fence of the instructions template. */
export function extractPromptBlock(templateMd) {
  const open = templateMd.indexOf("```markdown\n");
  const close = templateMd.lastIndexOf("\n```");
  if (open === -1 || close <= open) throw new Error("template has no ```markdown block");
  return templateMd.slice(open + "```markdown\n".length, close);
}

/** Parse the profile table: [{artifact, Software, DevOps, "Data-ML"}]. */
export function parseProfileTable(profilesMd) {
  const rows = profilesMd
    .split("\n")
    .filter((l) => l.trim().startsWith("|"))
    .map((l) => l.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim()));
  // rows[0] is the header, rows[1] the --- separator
  return rows.slice(2).map((cells) => {
    const row = { artifact: cells[0] };
    for (const [name, i] of Object.entries(PROFILE_COLUMNS)) row[name] = cells[i] ?? "";
    return row;
  });
}

function profileSection(table, profiles) {
  if (!profiles.length) return "";
  const lines = table.map((row) => {
    if (profiles.length === 1) return `- ${row.artifact}: ${row[profiles[0]]}`;
    return `- ${row.artifact}: ${profiles.map((p) => `${p}: ${row[p]}`).join("; ")}`;
  });
  return `## What each artifact means in this project\n${lines.join("\n")}\n\n`;
}

const oneLine = (v) => (Array.isArray(v) ? v.map((x) => x.trim()).filter(Boolean).join(", ") : v || "").trim().replace(/\s*\n\s*/g, ", ");
const ruleLines = (rules) => (rules || []).map(oneLine).filter(Boolean).map((r) => `- ${r}`);

/** The developer's own description of the project, or nothing when it is not given. */
function aboutLines(opts) {
  const lines = [["What it is for", opts.about], ["Who uses it", opts.users], ["Main things it must do", Array.isArray(opts.features) ? opts.features.map(oneLine).filter(Boolean).join("; ") : opts.features]]
    .filter(([, value]) => oneLine(value))
    .map(([label, value]) => `- ${label}: ${oneLine(value)}`);
  if (lines.length) lines.push("- This description is the developer's first outline, not approved requirements. Turn it into numbered requirements, ask about every gap, and have them approved at G1.");
  return lines;
}

/**
 * Build the prompt.
 * opts: {name, about, users, features: string|string[], profiles: string[], stack, rules: string[], asvs: 1|2|3, security: boolean}
 */
export function buildPrompt(templateMd, profilesMd, opts) {
  const profiles = (opts.profiles || []).filter((p) => PROFILES.includes(p));
  const stack = oneLine(opts.stack) || "to be decided in Phase 1";
  let text = extractPromptBlock(templateMd);
  text = text.replace("## Phases", `${profileSection(parseProfileTable(profilesMd), profiles.length ? profiles : ["Software"])}## Phases`);

  if (opts.security === false) {
    text = text.replace(/## Security and assurance[^\n]*\n[\s\S]*?(?=\n## )\n/, "");
    text = text.replace("- All tests pass and security scans meet the gate rules.", "- All tests pass.");
  } else {
    const level = [1, 2, 3].includes(Number(opts.asvs)) ? Number(opts.asvs) : 2;
    text = text.replace("Level <2>", `Level ${level}`);
  }
  // The developer's own words go in last, through functions, so nothing in them is read as a pattern or a heading.
  text = text.replace("<Project name>", () => oneLine(opts.name) || "Project");
  text = text.replace(/^- Type \/ profile: .*$/m, () => [`- Type / profile: ${profiles.join(" + ") || "Software"}`, ...aboutLines(opts)].join("\n"));
  text = text.replace(/^- Stack: .*$/m, () => `- Stack: ${stack}`);
  text = text.replace(/^- Prefer open-source tools\.$/m, (line) => [line, ...ruleLines(opts.rules)].join("\n"));
  return text.trim() + "\n";
}

/** The project lines the DevOps form fills in: [form field, start of the line in the template]. */
const DEVOPS_LINES = [
  ["platform", "- Platform: "],
  ["hosting", "- Hosting: "],
  ["environments", "- Environments: "],
  ["tools", "- Tools already in use or wanted: "],
  ["securityNeeds", "- Security and compliance needs: "],
  ["reporting", "- Monitoring and reports: "],
];

/**
 * Build the DevOps prompt. A field left empty keeps the template's "not decided" text without its brackets.
 * opts: {name, about, users, features, platform, hosting, environments: string|string[], tools, securityNeeds, reporting, rules: string[]}
 */
export function buildDevopsPrompt(templateMd, opts) {
  const lines = extractPromptBlock(templateMd).split("\n").flatMap((line) => {
    if (line.startsWith("# <Project name>")) return [line.replace("<Project name>", () => oneLine(opts.name) || "Project")];
    const field = DEVOPS_LINES.find(([, start]) => line.startsWith(start));
    if (line.startsWith("- Type: ")) return [line, ...aboutLines(opts)];
    if (field) return [field[1] + (oneLine(opts[field[0]]) || line.slice(field[1].length).replace(/^<|>$/g, ""))];
    if (line === "- Prefer open-source tools.") return [line, ...ruleLines(opts.rules)];
    return [line];
  });
  return lines.join("\n").trim() + "\n";
}

/** The text under "## heading", without the heading. */
function sectionBody(text, heading) {
  const start = text.indexOf(`\n## ${heading}\n`);
  if (start === -1) throw new Error(`no section "${heading}"`);
  const from = start + heading.length + 5;
  const end = text.indexOf("\n## ", from);
  return text.slice(from, end === -1 ? undefined : end).trim();
}

/** Number one part's phases with its own letter, S or D (A and E already number flows): "3. Queries" and "Phase 3" become "S3. Queries" and "Phase S3". */
function letterPhases(text, letter) {
  return text
    .replace(/^(\d+)\. /gm, `- ${letter}$1. `)
    .replace(/\b(phases?) (\d+)(?:( to |-)(\d+))?/gi, (_m, word, a, to, b) => `${word} ${letter}${a}${b ? `${to}${letter}${b}` : ""}`);
}

const PARTS = { software: ["Application", "S"], devops: ["Infrastructure", "D"] };

/** Build one prompt for a project with software and infrastructure. opts: those of the other two builders. */
export function buildCombinedPrompt(combinedMd, softwareMd, devopsMd, profilesMd, opts) {
  // Only the templates get letters, so a "phase 2" in the developer's own words stays as written.
  // What both parts share is given to one of them, so it appears once.
  const text = {
    software: buildPrompt(letterPhases(softwareMd, PARTS.software[1]), profilesMd, { ...opts, stack: opts.stack?.trim() || "to be decided in Phase S1", security: true }),
    devops: buildDevopsPrompt(letterPhases(devopsMd, PARTS.devops[1]), { ...opts, about: "", users: "", features: "", rules: [] }),
  };
  const project = sectionBody(text.software, "Project")
    .replace(/^- Type \/ profile: (.*)$/m, (_m, type) => `- Type / profile: ${type} + DevOps`)
    .split("\n");
  const infrastructure = sectionBody(text.devops, "Project").split("\n").filter((l) => !l.startsWith("- Type: ") && !project.includes(l));
  return (
    extractPromptBlock(combinedMd)
      .replace("<Project name>", () => oneLine(opts.name) || "Project")
      .replace("<project>", () => [...project, ...infrastructure].join("\n"))
      .replace(/^<(software|devops): (.+)>$/gm, (_m, part, heading) => {
        const [name, letter] = PARTS[part];
        const title = heading.startsWith("Phases") ? `${name} phases (${letter}1 to ${letter}10, in order, never skipped)` : heading;
        return `## ${title}\n${sectionBody(text[part], heading)}`;
      })
      .trim() + "\n"
  );
}

export function slugify(text) {
  return text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
}
