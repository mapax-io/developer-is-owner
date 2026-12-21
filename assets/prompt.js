// Builds a project's Developer is Owner prompt from the repo's own files:
// templates/project-instructions.md (the prompt) and profiles/README.md (the profile table).
// Pure functions, so the site and the tests use the same code.

export const PROFILES = ["Software", "DevOps", "Data-ML"];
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

/**
 * Build the prompt.
 * opts: {name, profiles: string[], stack, rules: string[], asvs: 1|2|3, security: boolean}
 */
export function buildPrompt(templateMd, profilesMd, opts) {
  const profiles = (opts.profiles || []).filter((p) => PROFILES.includes(p));
  const name = (opts.name || "").trim() || "Project";
  const stack = (opts.stack || "").trim().replace(/\s*\n\s*/g, ", ") || "to be decided in Phase 1";
  const rules = (opts.rules || []).map((r) => r.trim()).filter(Boolean);
  let text = extractPromptBlock(templateMd);

  text = text.replace("<Project name>", name);
  text = text.replace(/^- Type \/ profile: .*$/m, `- Type / profile: ${profiles.join(" + ") || "Software"}`);
  text = text.replace(/^- Stack: .*$/m, `- Stack: ${stack}`);
  if (rules.length) {
    text = text.replace(/^(- Prefer open-source tools\.)$/m, `$1\n${rules.map((r) => `- ${r}`).join("\n")}`);
  }
  text = text.replace("## Phases", `${profileSection(parseProfileTable(profilesMd), profiles.length ? profiles : ["Software"])}## Phases`);

  if (opts.security === false) {
    text = text.replace(/## Security and assurance[^\n]*\n[\s\S]*?(?=\n## )\n/, "");
    text = text.replace("- All tests pass and security scans meet the gate rules.", "- All tests pass.");
  } else {
    const level = [1, 2, 3].includes(Number(opts.asvs)) ? Number(opts.asvs) : 2;
    text = text.replace("Level <2>", `Level ${level}`);
  }
  return text.trim() + "\n";
}

export function slugify(text) {
  return text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
}
