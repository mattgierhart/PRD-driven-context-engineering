# PRD-CE Next: lean preview

A working prototype of the lean PRD-CE plugin. Instead of 47 stage skills, the core will have one
front-door skill per product verb (Explore, Shape, Decide, Build, Learn, plus Check). Each verb
carries hard-won product-management practice in playbooks and writes what it learns into the
Source-of-Truth graph, linked to what the project already knows.

The verbs arrive one pull request at a time. [`skills/`](skills/) holds the ones this copy ships, one
folder per verb, each with its playbooks. What they share is here from the start: one protocol, one
script that knows every record type, and templates. It is not the released plugin. The release would
ship these skills inside the existing `prd-ce` plugin as a major version, because a plugin's name is
permanent and current users should get the upgrade.

The verbs run in this order: Explore, then Decide (product type and target), Shape, Decide again
(build, buy or reuse, only when a feature needs a technology choice), Build, Learn, and back to
Explore. Check can run at any point. Asked "are we ready to build?", it names the first move that
is not yet sound and sends you there, not further down the line.

## Try it

From a PRD-CE project (or the example below):

```bash
claude --plugin-dir path/to/prototypes/prd-ce-next
```

Then ask for what you need. For Explore, for example, "frame the problem for small venues with menu
screens", "write up my interview with a café owner", or "who do we compete with?". You can also call
it directly: `/prd-ce-next:explore mom-test`.

## See your whole product

Type `/prd-ce-next:map` and the records become one picture: customers and evidence, the market and the
choices made about it, the experience, the offer, what is built and tested, and what is being learned. Code
joins through its `@implements` and `@verifies` tags. Empty places show as what is not recorded yet.

It writes three files into `product-map/`: a page that opens in any browser with no server (click a
record to see what it rests on), `PRODUCT_MAP.md` with what the map says, and `product-graph.json` for
other tools. The report names the records with the most links, the weakest claims and the choices with the
least evidence behind them that carry the most, features with no code or test, and code that names a
record nobody holds. It gives no score and no verdict, and it changes no record. Graphify maps a codebase;
this maps the product around it, and the tags join the two.

It costs nothing until you call it: the skill is manual-only, so its description never loads into a session.

```bash
python3 skills/map/scripts/product_map.py --repo examples/signage/after --out /tmp/signage-map
```

Try the script on the example project without Claude:

```bash
cd prototypes/prd-ce-next
python3 skills/explore/scripts/sot_graph.py --repo examples/signage/after orient
python3 skills/explore/scripts/sot_graph.py --repo examples/signage/after related CFD-001 --depth 2
python3 skills/explore/scripts/sot_graph.py --repo examples/signage/after delta --against examples/signage/before
```

## What is inside

```
prd-ce-next/
├── .claude-plugin/plugin.json
├── shared/                         the one place to edit what every verb shares
│   ├── graph-protocol.md           how evidence, claims, choices and links are written
│   ├── scripts/sot_graph.py        read-only graph lens: orient, related, next-id, check, delta
│   ├── templates/                  authoring templates for a front door and a playbook
│   └── sync.py                     copies the protocol and the script into every skill
├── skills/<verb>/                  one folder per verb, such as skills/explore/
│   ├── SKILL.md                    front door: playbook router, the five-step loop, ground rules
│   ├── graph-protocol.md           generated copy
│   ├── scripts/sot_graph.py        generated copy
│   └── playbooks/*.md              one method each
├── skills/map/                     the product map: run by hand, writes product-map/, edits no record
├── examples/signage/               a fictional project before and after an Explore session
├── evals/                          `claude plugin eval` cases (with and without the plugin)
└── tests/                          the script, the sync, every skill's shape, every worked example
```

Each skill carries its own copy of the protocol and the script, because a skill has to work alone.
Edit the files in `shared/`, never the copies, then run the sync. The tests fail when a copy drifts.

```bash
python3 shared/sync.py              # write the copies
python3 shared/sync.py --check      # exit 1 and name each copy that drifted
python3 -m pytest tests -q
```

Only each skill's name and description load into every session (about 80 tokens a verb). A front door
loads when its verb runs; a playbook and the protocol load only when the work needs them. There are
no hooks, so nothing runs in repositories that are not PRD-CE projects.

## How Explore works

1. **Orient**: read what the graph already knows about the topic (`orient`, `related`).
2. **Pick**: choose the playbook and depth, and name the claim being tested.
3. **Work**: ask the playbook's questions with the person and run its research moves.
4. **Write**: reconcile each finding with existing records (new, strengthens, contradicts, same
   fact, or changed meaning) and write records with typed links, evidence tier, confidence, and a
   Next Target. Everything starts as Proposed until the person says yes, which can be one tap on a
   choice prompt.
5. **Check and report**: `check` enforces the protocol, including **earned confidence**: a claim
   cannot state more confidence than its linked evidence supports. A choice has no score; the script
   shows the evidence behind it. `delta` shows what changed. The
   report opens with a plain answer to what the person asked, bad news first.

The script uses only the Python standard library and never calls a model, so checks are fast,
free, and repeatable.

## What the shared script knows

It reads and checks the record types of every verb, whether or not that verb is in `skills/` yet:
values, metrics, features, personas, journeys, rules, decisions, epics, tests, feedback, readings,
opportunities, and lessons, next to Explore's own. It reads epics as whole files and metrics from a
project's `README.md`. `orient --for <verb>` lists the gaps a verb would work on, such as features
in no epic. When a new Target rule replaces an old one, `check` names each value, persona, feature,
metric and journey written for the old one, so they get reread.

## Evals

`evals/` holds the cases for `claude plugin eval`. Explore's are: writing up an interview as a linked
record, framing a new idea without inventing evidence, and refusing to raise confidence on compliments.
By default each case runs with and without the plugin, so the report shows what the plugin adds. Some seed the
example project, so they need `--scaffold` and a Bash grant:

```bash
claude plugin eval . --scaffold --allow-tools "Bash(python3:*)" --runs 3
```

**Results, 2026-12-24, all six skills joined, Claude Opus 5.6:** 211 of 215 runs passed, and 34 of 35 cases passed
every run, at 5 or 10 runs a case. The exception is `learn-harvest-notes`, 6 of 10: three replies asked about a
decision in the notes beside the question it should have kept apart, and one told a question as a fact. It took
six rounds and 955 runs. Of the 97 that failed on the way, separate reviewers put 72 on the skill, 17 on the eval
and 8 on a one-off slip.

What that does not show: how the skills compare with no plugin (these runs had no such arm), how other models do,
the app's choice prompt (eval runs do not offer it), or slips rarer than one in ten.

## Status

Prototype 0.2.0, December 2026. Every verb in `skills/` is a preview. Draft rules that need the
author's judgment are marked "draft" in `shared/graph-protocol.md`: the record types, who writes
what, which Target rule a design was made for, one evidence record per source and its exception for
competitors, the tier scale's direction, how a measured reading is rated, what a claim
earns and what counts as support, what stands behind a choice, who may raise a claim's score, facts about your own
systems, reconciling with older records and retiring accepted ones, what counts as a yes, when
evidence is rejected, projects that start in the middle, demos closed without a test, who starts an epic, accepted risks, features that others need, the checks on
values, features, journeys, tests and prerequisite loops, and the one-way-door warning. Headings,
fields and links follow the V2 blueprint (sections 6.6, 6.7); the 1 to 5 score, proposed records in
the SoT, and epics as whole files are this prototype's own. The example project is fictional: every
person, company, and number in it is invented to show the format.

## License

MIT. See [LICENSE](LICENSE).
