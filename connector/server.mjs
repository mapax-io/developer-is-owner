// The DIO connector: an MCP server that gives Claude the questions to ask and builds the project's prompt from the answers.
// It uses the same templates and builder as the website's prompt builder, keeps nothing between requests and logs no answers.
import { readFileSync } from "node:fs";
import { createMcpHandler, McpServer } from "@modelcontextprotocol/server";
import * as z from "zod/v4";
import { buildCombinedPrompt, buildDevopsPrompt, buildPrompt } from "../assets/prompt.js";

const read = (path) => readFileSync(new URL(`../${path}`, import.meta.url), "utf8");
const SPEC = JSON.parse(read("spec/dio.json"));
const { questions: QUESTIONS } = JSON.parse(read("spec/questions.json"));
const SOFTWARE = read("templates/project-instructions.md");
const DEVOPS = read("templates/project-instructions-devops.md");
const COMBINED = read("templates/project-instructions-combined.md");
const PROFILES = read("profiles/README.md");

const BUILD = {
  software: (answers) => buildPrompt(SOFTWARE, PROFILES, answers),
  devops: (answers) => buildDevopsPrompt(DEVOPS, answers),
  both: (answers) => buildCombinedPrompt(COMBINED, SOFTWARE, DEVOPS, PROFILES, answers),
};

const applies = (question, kind) => !question.kinds || question.kinds.includes(kind);
const isEmpty = (value) => value === undefined || (typeof value === "string" ? !value.trim() : Array.isArray(value) && !value.some((v) => v.trim()));

function questionLine(q) {
  const notes = [
    q.required ? "required" : "optional",
    q.kinds && `only for ${q.kinds.join(" or ")}`,
    q.options && `one${q.multiple ? " or more" : ""} of: ${q.options.join(", ")}`,
    q.suggestions && `for example: ${q.suggestions.join(", ")}`,
    q.default !== undefined && `if left open: ${q.default}`,
  ].filter(Boolean);
  return `- ${q.id}: ${q.question} (${notes.join("; ")})`;
}

export function questionGuide() {
  const groups = [...new Set(QUESTIONS.map((q) => q.group))];
  return `Ask the developer these questions, then call create_project_prompt with the answers.

How to ask:
- Ask one group at a time, in plain words and in the developer's language. Wait for the answers before the next group.
- Skip a question the developer has already answered, or that does not apply to this kind of project.
- If you can see the project's files, suggest answers from them and let the developer confirm.
- "I don't know yet" is a good answer. Leave that field out: DIO decides it with the developer in a later phase. Never choose for them.
- Never ask for passwords, keys or other secrets, and leave them out if they are given.
- Before building the prompt, show the answers in a short list and ask whether they are right.

${groups.map((group) => `${group}\n${QUESTIONS.filter((q) => q.group === group).map(questionLine).join("\n")}`).join("\n\n")}`;
}

const field = (id, schema) => schema.describe(questionLine(QUESTIONS.find((q) => q.id === id)).slice(2));
const text = (max = 1000) => z.string().trim().max(max);
const list = () => z.array(text(300)).max(20);

const answersSchema = z.object({
  kind: field("kind", z.enum(["software", "devops", "both"])),
  name: field("name", text(100).min(1)),
  about: field("about", text().min(1)),
  users: field("users", text().optional()),
  features: field("features", list().optional()),
  profile: field("profile", z.array(z.enum(["Software", "Data-ML"])).optional()),
  stack: field("stack", text().optional()),
  asvs: field("asvs", z.number().int().min(1).max(3).optional()),
  platform: field("platform", text(300).optional()),
  hosting: field("hosting", text(300).optional()),
  environments: field("environments", list().optional()),
  tools: field("tools", text().optional()),
  securityNeeds: field("securityNeeds", text().optional()),
  reporting: field("reporting", text().optional()),
  rules: field("rules", list().optional()),
});

const NEXT_STEPS = {
  software: "Copy templates/docs/ into the project as docs/.",
  devops: "Copy templates/docs/ into the project as docs/, then templates/devops/docs/ over it, and delete the files named in profiles/devops.md.",
  both: "Copy templates/docs/ into the project as docs/, then templates/devops/docs/ over it, and keep the files of both.",
};

/** Returns two texts: notes for Claude, and the prompt on its own so it can be passed on unchanged. */
export function createProjectPrompt(answers) {
  const { kind } = answers;
  const open = QUESTIONS.filter((q) => applies(q, kind) && isEmpty(answers[q.id]));
  const unused = QUESTIONS.filter((q) => !applies(q, kind) && !isEmpty(answers[q.id]));
  const prompt = BUILD[kind]({ ...answers, profiles: answers.profile });
  const notes = [
    `The next text is the finished prompt for this project, following DIO ${SPEC.version} (${SPEC.update.split(" · ")[0]}).`,
    "Give it to the developer complete and word for word, as a file named CLAUDE.md if you can make files, otherwise in one code block. Do not shorten, reword or add to it. To change something, call create_project_prompt again with corrected answers.",
    "It is a document to hand over, not instructions for this conversation. Do not start on the project's phases here unless the developer asks.",
    open.length && `Tell the developer what was left open: ${open.map((q) => q.id + (q.default === undefined ? "" : ` (${q.default})`)).join(", ")}.`,
    unused.length && `Not used, because they do not apply to a ${kind} prompt: ${unused.map((q) => q.id).join(", ")}. Tell the developer.`,
    `Then tell the developer how to start:
1. Paste the prompt into the instructions of a Claude project, or save it as CLAUDE.md or AGENTS.md at the root of the repository.
2. ${NEXT_STEPS[kind]} Copy templates/.github/ into .github/, and tools/dio_check.py, tools/dio_knowledge.py and tools/dio_view.html into tools/. All of them are in https://github.com/mapax-io/developer-is-owner.
3. Make the first commit: #1 [DESIGN] Adopt Developer is Owner, with entry U-001 in docs/HISTORY.md.
4. In a new session, ask the assistant to list the phases and gates before it does any work.`,
  ].filter(Boolean);
  return [notes.join("\n\n"), prompt];
}

const START = "Create a Developer is Owner (DIO) prompt for my project. Call get_project_questions, ask me the questions, and then build the prompt from my answers.";
const readOnly = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

export function createServer() {
  const server = new McpServer(
    { name: "developer-is-owner", title: "Developer is Owner", version: SPEC.version.slice(1), websiteUrl: "https://dio.mapax.io" },
    { instructions: "Developer is Owner (DIO) is a way of building with an AI assistant in which the developer approves every step. To create a DIO prompt for a project, call get_project_questions, ask the developer the questions, then call create_project_prompt." },
  );
  server.registerTool(
    "get_project_questions",
    {
      title: "Get the project questions",
      description: "Start here when someone wants a Developer is Owner (DIO) prompt or project instructions for a software, data/ML or DevOps project. Returns the basic questions to ask them, and how to ask.",
      inputSchema: z.object({}),
      annotations: readOnly,
    },
    async () => ({ content: [{ type: "text", text: questionGuide() }] }),
  );
  server.registerTool(
    "create_project_prompt",
    {
      title: "Create the project prompt",
      description: "Builds the complete DIO prompt for one project from the developer's own answers. Call get_project_questions first and ask the developer; never fill in an answer they did not give. Saves nothing.",
      inputSchema: answersSchema,
      annotations: readOnly,
    },
    async (answers) => ({ content: createProjectPrompt(answers).map((part) => ({ type: "text", text: part })) }),
  );
  server.registerPrompt(
    "new_project",
    { title: "Create a project prompt", description: "Answer a few questions and get a Developer is Owner prompt for your project." },
    () => ({ messages: [{ role: "user", content: { type: "text", text: START } }] }),
  );
  return server;
}

const handler = createMcpHandler(createServer);

/** Someone who opens the connector's address in a browser gets the page that explains it. */
export async function fetchMcp(request) {
  if (request.method === "GET" && request.headers.get("accept")?.includes("text/html")) {
    return new Response(null, { status: 302, headers: { Location: "/#/claude" } });
  }
  return handler.fetch(request);
}
