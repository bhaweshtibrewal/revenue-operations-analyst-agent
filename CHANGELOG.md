# Changelog

All notable changes to Revenue Operations Analyst Agent are listed here. Versions follow semantic versioning.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Revenue Operations Analyst: one clean customer list out of many". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `route.py` and `one_list.py` ask git whether `--out` would be tracked. In a folder that came with its own `.git/config` that could start a program on your computer. The git calls no longer start anything that config names. A plain `git clone` does not bring such a config, a zip or a copied folder can.
- Fixed: `route.py --out` wrote over an existing plan without a word, also one you had corrected by hand. It stops now and asks for a new name. If you run it on a schedule with the same name, put the date in the name.
- Fixed: `one_list.py` printed what people typed as their source or status, which can hold an address or a phone number. The screen says "hidden, see --out" for those now and shows no control codes.
- Fixed: an amount such as `1.234 €` was counted as 1.23. It can be a thousand or one and a bit, so the row is named as not readable now and the run ends with exit 1. Totals from earlier runs on exports with such amounts are too low: run them again with `1234` or `1.234,00`.

## v0.5.0

- New: `scripts/one_list.py` joins the exports of form, calendar, payments, newsletter and CRM into one row for each person. It finds people who said stop and are still active, failed payments that were never made good, people who asked and are in no other list, buyers who are still sold to, doubles and the first source of every buyer. The screen shows file and line, never an address.
- New: `references/one-list.md` says which exports to take, what to do with each finding and how to carry a person's id into a Stripe or Paddle payment.
- New: `examples/` holds five invented exports.
- Changed: a founder with a few hundred contacts in several tools is the default. Routing between several owners, stage stamps and the ad ledger moved to the references. `SKILL.md` is shorter.
- The worked example starts with one founder. The small team's example follows.

## v0.4.1

- Fixed: two leads with "n/a" as their email, or a phone of all zeros, were treated as one person and the second joined the account of the first. Such a cell never matches now and is noted in `flags`.
- Fixed: a phone with an extension did not match the account it belongs to, so a known customer got a new account and another owner.
- Fixed: strangers at yahoo.co.uk, hotmail.fr and other country versions of free mail were matched as one company.
- Fixed: `--free-mail a.com,b.com` (and `free_mail` in the profile) was read as one domain, so neither counted.
- Fixed: a file saved by Excel as "CSV UTF-8" crashed the script or left `lead_id` empty. A missing column, a missing file or a file with no leads is now one error line and exit 2.
- Fixed: `--out` could point at the leads or accounts file and overwrite it. That is refused now, and so is a folder where git cannot say whether it tracks the file.
- `SKILL.md` and the README now say what the script does not see.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `revenue-operations-analyst-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
