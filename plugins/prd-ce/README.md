# PRD-Led Context Engineering (`prd-ce`)

A product method for Claude Code. It keeps your requirements, decisions and specs as linked
Markdown files in your own repository, so Claude works from what you decided instead of guessing.

You move a product through ten stages, from v0.1 (the problem) to v1.0 (adoption). Each stage has
skills that ask the questions, write the answers down with an ID such as `BR-001` or `UJ-002`, and
score whether the evidence is strong enough to move on.

## What you get

| Part | What it does |
| --- | --- |
| 47 skills | One for each product decision (problem framing, pricing, user journeys, architecture, launch and more), plus helpers that check gates, register IDs and tidy notes |
| 4 agents | `horizon` (market), `studio` (design), `devlab` (build) and `metro` (operations), each with its own memory file in your repository |
| 6 hooks | Load the right files, check scope and remind Claude to keep specs current. Each one is described below |
| Scoring scripts | `readiness.py` scores your specs as PASS, WARN or BLOCK. The score is computed, with no model calls |

## Get started

1. Install the plugin and open an empty repository, or one with no product docs yet.
2. Run `/prd-ce:init`. It adds `PRD.md`, `SoT/`, `epics/` and the agent memory files. These are
   yours to edit.
3. Say "Let's frame the problem" to start stage v0.1.

You need Bash and git. Python 3.10 or later with PyYAML is needed for the readiness score.

## What the hooks do

Hooks run on their own while the plugin is on, **in every project where it is on**. They are Bash
scripts in `hooks/` that read files in your project. None of them uses the network, and none of
them commits or pushes.

| When it runs | Script | What it does | Does it change or stop anything? |
| --- | --- | --- | --- |
| A session starts | `context-validation.sh` | Tells Claude which project files to read first, and warns if core files are missing or another session has the current work unit | No. It adds instructions to the session |
| You send a message | `context-density-gate.sh` | If the message starts work on an epic or asks for a gate check, reports whether that epic is too thin, too long or too broad | No. It adds a note |
| Claude is about to write or edit a file | `traceability-gate.sh` | Checks that exactly one epic is marked `In Progress` before a source file changes. Markdown files and the `SoT/`, `epics/`, `temp/` and `.claude/` folders are exempt | **Yes. It asks you to approve the write** when that isn't the case |
| Claude has written or edited a file | `sot-sync-reminder.sh` | Reminds Claude to update the matching specs after a source file changes | No. It adds a reminder |
| A subagent starts | `subagent-memory-load.sh` | Gives the agent its own `.claude/agents/<name>/MEMORY.md` | No. It adds that file to the agent's context |
| A subagent finishes | `subagent-memory-save.sh` | Asks the agent to write down what it learned. If you keep `status/metrics.json`, also reports where it disagrees with your README | **Yes. It runs `git add` on that one memory file** so you can review and commit it. It stages nothing else |

If you use the plugin for only some of your work, turn it on for those projects rather than for all
of them. Otherwise the first and third hooks also speak up in repositories that don't use the method.

## Your files and your data

Everything the method writes is Markdown, JSON or YAML in your repository. The plugin has no server
and no account, and it collects nothing.

## More

- [Documentation and source](https://github.com/mattgierhart/PRD-driven-context-engineering)
- [Report a problem](https://github.com/mattgierhart/PRD-driven-context-engineering/issues)
- License: MIT
