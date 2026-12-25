# Create your project's prompt with Claude

Add the Developer is Owner (DIO) connector to Claude, and Claude asks you a few basic questions about your project, then builds a DIO prompt made for it. It works for software and data/ML projects, for DevOps projects, and for one project with both.

**Connector address:** `https://dio.mapax.io/mcp`

## Add it to Claude

**On claude.ai or in the Claude app**

1. Open [Customize > Connectors](https://claude.ai/customize/connectors) and choose **Add custom connector**. On a Team or Enterprise plan, an owner adds it first in [Organization settings > Connectors](https://claude.ai/admin-settings/connectors).
2. Enter the name `Developer is Owner` and the address above.
3. If it asks for authentication, choose **No sign-in**. There is no account and no key.
4. Click **Add**.

**In Claude Code**

```text
claude mcp add --transport http developer-is-owner https://dio.mapax.io/mcp
```

Any other assistant that supports remote MCP servers can use the same address.

## Use it

Start a new chat with the connector turned on and write:

> Create a DIO prompt for my project.

1. Claude asks what kind of project it is, what it is called and what it is for, who uses it, and what it must do. Then it asks about the application, the infrastructure, or both.
2. Answer in your own words. "I don't know yet" is fine: the prompt then has that decided with you in a later phase.
3. Check the list of your answers, and Claude gives you the finished prompt.
4. Paste it into the instructions of a Claude project, or save it as `CLAUDE.md` or `AGENTS.md` at the root of your repository. Claude also tells you which [templates](templates/) to copy.

Your description of the project goes into the prompt as a first outline, not as approved requirements. You still approve every requirement at gate G1.

## What it asks

| About | Questions |
| --- | --- |
| Every project | Kind, name, what it is for, who uses it, main things it must do, extra rules |
| Software and data/ML | Application type, languages and frameworks, how strict security must be (OWASP ASVS level) |
| DevOps | Platform, hosting, environments, tools, security and compliance needs, monitoring and reports |

Only the kind, the name and what the project is for are required. The questions are in [spec/questions.json](spec/questions.json), and the [prompt builder](https://dio.mapax.io/#/prompt) on this site has the same ones as a form.

## What happens to your answers

Claude sends your answers to the connector, which puts them into the DIO templates and sends the prompt back. The connector does not save or log them, and it cannot read your chats, files or repositories. Still, do not put passwords, keys or other secrets in an answer.

If Claude cannot use a connector, the [prompt builder](https://dio.mapax.io/#/prompt) makes the same prompt in your browser, without sending your answers anywhere.
