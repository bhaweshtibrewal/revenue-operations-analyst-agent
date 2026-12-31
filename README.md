<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Revenue Operations Analyst Agent: One list out of five exports, with the people who fell between them. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Revenue Operations Analyst: one clean customer list out of many

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>One list out of five exports, with the people who fell between them.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.2" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/revenue-operations-analyst-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of one_list.py on five invented exports: 27 rows are 12 people. One said stop and is still active, one payment failed and three got no answer." width="100%"></picture></p>

</div>

**Revenue Operations Analyst Agent** is a free, open-source AI agent skill. It makes one list out of your form, calendar, payment, newsletter and CRM exports and shows what they hide: who said stop and still gets messages, whose payment failed, who got no answer and where the buyers came from. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Where the buyers really came from</h3>

<img align="right" src="assets/row-1.svg" alt="Where the buyers really came from: quoted from the worked example" width="470">

It names the first source of every buyer. When none is known it says so, and you ask.

<br clear="all">

<h3>Unclear is allowed</h3>

<img align="right" src="assets/row-2.svg" alt="Unclear is allowed: quoted from the worked example" width="470">

When the data cannot decide a stage, it says so and does not guess that the lead is cold.

<br clear="all">

<h3>Follow each campaign to the sale</h3>

<img align="right" src="assets/row-3.svg" alt="Follow each campaign to the sale: quoted from the worked example" width="470">

A ledger counts what happened to each campaign's leads after the click.

<br clear="all">

<h3>No false credit for an ad</h3>

<img align="right" src="assets/row-4.svg" alt="No false credit for an ad: quoted from the worked example" width="470">

A lead who was already on the way before the ad is counted apart.

<br clear="all">

**What it won't do:** choosing the next programme for each audience (use the [Demand Generation Manager Agent](https://github.com/bhaweshtibrewal/demand-generation-manager-agent)), sending cold email (use the [Outbound Automation Engineer Agent](https://github.com/bhaweshtibrewal/outbound-automation-engineer-agent)) or judging ads (use the [Paid Media Manager Agent](https://github.com/bhaweshtibrewal/paid-media-manager-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

0. Joins your exports into one row for each person and names what needs a fix (`scripts/one_list.py`).
1. Lists every place a lead arrives and what each one captures. Partners and affiliates keep their own funnel.
2. Writes one routing rule. A match by email or phone becomes a task for the account owner. A new person becomes a new account with an owner and a first task. A domain-only match goes to review.
3. Stamps every new lead with its audience, its stage at entry (cold, in the funnel or existing) and the reason, inside your own form handler or CRM workflow.
4. Fills a missing phone or email from your own records in a fixed order and labels any outside lookup.
5. Simulates the rule on exported data (`scripts/route.py`) before anyone touches the CRM, and refuses to write raw rows anywhere git would track.
6. Writes down what a qualified lead is, the stage words and where attribution stops.
7. Keeps a lead-quality ledger per paid campaign: on target, called, entered the journey, converted.
8. Cleans visitor or event exports into a call list with a reason for every removed row.

The script uses only the Python standard library. It plans and never writes to a CRM. Run the tests with `python3 tests/run_all.py`.

</details>

<details>
<summary><b>Repeat the run on this page</b></summary>

The run is captured from the files in this repo and shortened. To repeat it:

```bash
git clone https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent
cd revenue-operations-analyst-agent/examples
python3 ../skills/revenue-operations-analyst-agent/scripts/one_list.py --forms form.csv --calls calendar.csv --paid payments.csv --news newsletter.csv --crm crm.csv
```

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent
cd revenue-operations-analyst-agent/examples
python3 ../skills/revenue-operations-analyst-agent/scripts/one_list.py --forms form.csv --calls calendar.csv --paid payments.csv --news newsletter.csv --crm crm.csv | sed -n 7,22p
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/revenue-operations-analyst-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add revenue-operations-analyst -- npx -y bhaweshtibrewal-crew --only revenue-operations-analyst-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

The skill works first and sets up later. It asks for two or more exports. After the first result it can save your answers in
`.crew/revenue-operations-analyst-agent.md`, next to `.crew/profile.md` (shared by every crew member), when you agree. Say "reconfigure" later
to change them. No secrets are stored, only environment variable names.

## How it works

1. The skill is one folder: `skills/revenue-operations-analyst-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Never change a live CRM, a newsletter list or a payment account. You give the list of changes, the user makes them.
- No address, name or phone number in a chat, a report or git. File and line, or an id.
- Someone who said stop is out of every list, whatever another list says.
- Never guess an address. Data from outside is labelled as outside data.
- A stage or a source that cannot be decided is "unclear" or "not known", never a guess.
- Fewer than about 10 buyers: a hint, not a result. Short, plain sentences.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "We added a new form. Where should its leads go?"
- "The same company shows up three times in our CRM. Fix the routing."
- "Tag every new lead as cold, mid-journey or existing customer as soon as it arrives."
- "Which ad campaign sends leads that sales can actually close?"
- "Write our definition of a qualified lead and who gets credit for it."
- "Clean this visitor export into a list sales can call."

## Example prompts

```text
Leads from our pricing calculator and our contact form go to different people and we get duplicates.
Here are anonymised exports of accounts and last month's leads. Simulate one routing rule and tell me what changes.

Stamp every new lead as cold, in the funnel or existing at entry, with a reason, using only our own records.

Build a lead-quality ledger for our two paid lead-form campaigns. A 14-day grace period. Counts only in the summary.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Revenue Operations Analyst Agent is one folder in the open Agent Skills format (`skills/revenue-operations-analyst-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install revenue-operations-analyst-agent@bhaweshtibrewal` or copy `skills/revenue-operations-analyst-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/revenue-operations-analyst-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent
mkdir -p ~/.agents/skills && cp -R revenue-operations-analyst-agent/skills/revenue-operations-analyst-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Revenue Operations Analyst Agent?

Revenue Operations Analyst Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It makes one list out of your form, calendar, payment, newsletter and CRM exports and shows what they hide: who said stop and still gets messages, whose payment failed, who got no answer and where the buyers came from.

### Is Revenue Operations Analyst Agent a Claude skill?

Yes. Revenue Operations Analyst Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Revenue Operations Analyst Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Revenue Operations Analyst Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/revenue-operations-analyst-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Revenue Operations Analyst Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Revenue Operations Analyst Agent installed?

Run `npx skills add bhaweshtibrewal/revenue-operations-analyst-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Revenue Operations Analyst Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install revenue-operations-analyst-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/revenue-operations-analyst-agent
/plugin install revenue-operations-analyst-agent@revenue-operations-analyst-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/revenue-operations-analyst-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent
cp -R revenue-operations-analyst-agent/skills/revenue-operations-analyst-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/revenue-operations-analyst-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/revenue-operations-analyst-agent/SKILL.mdthe workflow (Agent Skills format)
skills/revenue-operations-analyst-agent/scripts/route.py
skills/revenue-operations-analyst-agent/scripts/one_list.py
skills/revenue-operations-analyst-agent/references/routing rule, qualification and attribution, raw data handling
tests/                            offline tests: python3 tests/run_all.py
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/revenue-operations-analyst-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

<details>
<summary><b>More</b></summary>

## What the scripts do not see

`one_list.py`: It does not see a person with another address and another name, a no said on the phone or a refund that is not in the export.
The same name with two addresses is shown, never joined.

`route.py`: It does not see your live CRM, or two people who share one phone number (they match as one).
It compares the last ten digits of a phone, so a number typed without its area code does not match.

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent/issues/new?template=agent-got-it-wrong.yml&agent=Revenue%20Operations%20Analyst%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/revenue-operations-analyst-agent/edit/main/skills/revenue-operations-analyst-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Revenue Operations Analyst Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
