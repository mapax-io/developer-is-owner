import { after, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { Client, StreamableHTTPClientTransport } from "@modelcontextprotocol/client";
import api from "../../api/mcp.mjs";
import { buildDevopsPrompt, buildPrompt } from "../../assets/prompt.js";

const read = (path) => readFileSync(new URL(`../../${path}`, import.meta.url), "utf8");
const { questions } = JSON.parse(read("spec/questions.json"));
const base = { name: "Acme", about: "Staff search documents." };

// A real HTTP server in front of the function, as on Vercel.
const http = createServer(async (req, res) => {
  const body = ["GET", "HEAD"].includes(req.method) ? undefined : Buffer.concat(await Array.fromAsync(req));
  const answer = await api.fetch(new Request(`http://localhost${req.url}`, { method: req.method, headers: req.headers, body }));
  res.writeHead(answer.status, Object.fromEntries(answer.headers));
  res.end(Buffer.from(await answer.arrayBuffer()));
});
await new Promise((ready) => http.listen(0, "127.0.0.1", ready));
const url = new URL(`http://127.0.0.1:${http.address().port}/mcp`);
const connect = async (options) => {
  const client = new Client({ name: "test", version: "1.0.0" }, options);
  await client.connect(new StreamableHTTPClientTransport(url));
  return client;
};
const client = await connect();
after(async () => {
  await client.close();
  http.close();
  http.closeAllConnections();
});
const create = (args) => client.callTool({ name: "create_project_prompt", arguments: args });

test("clients of the old and the new protocol both get the tools", async () => {
  const modern = await connect({ versionNegotiation: { mode: "auto" } });
  assert.deepEqual([client.getProtocolEra(), modern.getProtocolEra()], ["legacy", "modern"]);
  for (const c of [client, modern]) {
    const { tools } = await c.listTools();
    assert.deepEqual(tools.map((t) => t.name), ["get_project_questions", "create_project_prompt"]);
    assert.ok(tools.every((t) => t.annotations.readOnlyHint));
  }
  await modern.close();
});

test("the questions tool returns every question", async () => {
  const { content } = await client.callTool({ name: "get_project_questions", arguments: {} });
  for (const q of questions) assert.ok(content[0].text.includes(`- ${q.id}: ${q.question}`), q.id);
});

test("the prompt tool takes exactly the questions, with the same ones required", async () => {
  const { tools } = await client.listTools();
  const { properties, required } = tools[1].inputSchema;
  assert.deepEqual(Object.keys(properties), questions.map((q) => q.id));
  assert.deepEqual(required, questions.filter((q) => q.required).map((q) => q.id));
});

test("each kind gives the prompt the website gives", async () => {
  const software = { ...base, kind: "software", stack: "FastAPI", asvs: 3, features: ["Search", "Report"] };
  const devops = { ...base, kind: "devops", platform: "k3s on 3 servers", environments: ["staging", "production"] };
  assert.equal((await create(software)).content[1].text, buildPrompt(read("templates/project-instructions.md"), read("profiles/README.md"), software));
  assert.equal((await create(devops)).content[1].text, buildDevopsPrompt(read("templates/project-instructions-devops.md"), devops));
  const both = (await create({ ...software, ...devops, kind: "both" })).content[1].text;
  for (const line of ["# Acme: ", "- What it is for: Staff search documents.", "- Stack: FastAPI", "- Platform: k3s on 3 servers"]) assert.equal(both.split(line).length, 2, line);
});

test("the notes name what was left open and what was not used", async () => {
  const [notes] = (await create({ ...base, kind: "software", platform: "Kubernetes" })).content;
  assert.match(notes.text, /left open: users, features, .*stack \(decided in phase 1\)/);
  assert.match(notes.text, /Not used, because they do not apply to a software prompt: platform\./);
  assert.ok(!notes.text.includes("Staff search documents"));
});

test("missing, wrong and oversized answers are refused", async () => {
  for (const args of [{ kind: "software", name: "Acme" }, { ...base, kind: "mobile" }, { ...base, kind: "software", name: " " }, { ...base, kind: "software", about: "x".repeat(1001) }]) {
    assert.equal((await create(args)).isError, true);
  }
});

test("the prompt menu entry starts the questions", async () => {
  const { messages } = await client.getPrompt({ name: "new_project" });
  assert.match(messages[0].content.text, /get_project_questions/);
});

test("a browser is sent to the page that explains the connector", async () => {
  const answer = await fetch(url, { headers: { accept: "text/html" }, redirect: "manual" });
  assert.deepEqual([answer.status, answer.headers.get("location")], [302, "/#/claude"]);
});

test("the website form has the same questions and choices", () => {
  const html = read("index.html");
  const form = html.slice(html.indexOf('<form id="prompt-form"'), html.indexOf("</form>"));
  const names = new Set([...form.matchAll(/name="(\w+)"/g)].map((m) => m[1]));
  names.delete("security"); // a choice of the form only: whether the security section is included
  assert.deepEqual([...names].sort(), questions.map((q) => q.id).filter((id) => id !== "kind").sort());
  for (const q of questions.filter((q) => q.id !== "kind")) {
    for (const choice of [...(q.options ?? []), ...(q.suggestions ?? [])]) assert.ok(form.includes(`<option>${choice}</option>`) || form.includes(`value="${choice}"`), `${q.id}: ${choice}`);
  }
});

test("the deployment has the address and every file the connector reads", () => {
  const { functions, rewrites } = JSON.parse(read("vercel.json"));
  assert.deepEqual(rewrites, [{ source: "/mcp", destination: "/api/mcp" }]);
  const included = functions["api/mcp.mjs"].includeFiles;
  for (const [, path] of read("connector/server.mjs").matchAll(/read\("([^"]+)"\)/g)) {
    assert.ok(included.includes(path) || (path.startsWith("templates/project-instructions") && included.includes("templates/project-instructions*.md")), path);
  }
  assert.ok(read("CONNECTOR.md").includes("https://dio.mapax.io/mcp"));
});
