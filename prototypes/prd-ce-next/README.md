# PRD-CE Next: lean preview (Explore)

A working prototype of the lean PRD-CE plugin. Instead of 47 stage skills, the core will have one
front-door skill per product verb (Explore, Shape, Decide, Build, Learn, plus Check). Each verb
carries hard-won product-management practice in playbooks and writes what it learns into the
Source-of-Truth graph, linked to what the project already knows.

This preview ships one verb, **Explore**, with three playbooks. The other five are not written yet;
what they share is in place, so they can be added side by side: one protocol, one script that knows
every record type, and templates. It is not the released plugin. The release would ship these skills
inside the existing `prd-ce` plugin as a major version, because a plugin's name is permanent and
current users should get the upgrade.

The verbs run in this order: Explore, then Decide (product type and target), Shape, Decide again
(build, buy or reuse, only when a feature needs a technology choice), Build, Learn, and back to
Explore. Check can run at any point. Asked "are we ready to build?", it names the first move that
is not yet sound and sends you there, not further down the line.

## Try it

From a PRD-CE project (or the example below):

```bash
claude --plugin-dir path/to/prototypes/prd-ce-next
```

Then ask for what you need, for example "frame the problem for small venues with menu screens",
"write up my interview with a café owner", or "who do we compete with?". You can also call it
directly: `/prd-ce-next:explore mom-test`.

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
│   ├── graph-protocol.md           how records, evidence, confidence and links are written
│   ├── scripts/sot_graph.py        read-only graph lens: orient, related, next-id, check, delta
│   ├── templates/                  authoring templates for a front door and a playbook
│   └── sync.py                     copies the protocol and the script into every skill
├── skills/explore/
│   ├── SKILL.md                    front door: playbook router, the five-step loop, ground rules
│   ├── graph-protocol.md           generated copy
│   ├── scripts/sot_graph.py        generated copy
│   └── playbooks/
│       ├── problem-framing.md
│       ├── mom-test.md
│       └── competitive-landscape.md
├── examples/signage/               a fictional project before and after an Explore session
├── evals/                          three `claude plugin eval` cases (with and without the plugin)
└── tests/                          the script, the sync, every skill's shape, every worked example
```

Each skill carries its own copy of the protocol and the script, because a skill has to work alone.
Edit the files in `shared/`, never the copies, then run the sync. The tests fail when a copy drifts.

```bash
python3 shared/sync.py              # write the copies
python3 shared/sync.py --check      # exit 1 and name each copy that drifted
python3 -m pytest tests -q
```

Only the skill's name and description load into every session (about 80 tokens). The front door
loads when Explore runs; a playbook and the protocol load only when the work needs them. There are
no hooks, so nothing runs in repositories that are not PRD-CE projects.

## How Explore works

1. **Orient**: read what the graph already knows about the topic (`orient`, `related`).
2. **Pick**: choose the playbook and depth, and name the claim being tested.
3. **Work**: ask the playbook's questions with the person and run its research moves.
4. **Write**: reconcile each finding with existing records (new, strengthens, contradicts, same
   fact, or changed meaning) and write records with typed links, evidence tier, confidence, and a
   Next Target. Everything starts as Proposed until the person accepts it.
5. **Check and report**: `check` enforces the protocol, including **earned confidence**: a claim
   cannot state more confidence than its linked evidence supports. `delta` shows what changed.

The script uses only the Python standard library and never calls a model, so checks are fast,
free, and repeatable.

## What is ready for the next verbs

The shared script already reads and checks the record types the other verbs will write: values,
metrics, features, personas, journeys, rules, decisions, epics, tests, feedback, readings,
opportunities, and lessons. It reads epics as whole files and metrics from a project's `README.md`.
`orient --for <verb>` lists the gaps a verb would work on, such as features in no epic. No skill
writes these records yet.

## Evals

`evals/` holds three cases for `claude plugin eval`: writing up an interview as a linked record,
framing a new idea without inventing evidence, and refusing to raise confidence on compliments.
Each runs with and without the plugin, so the report shows what the plugin adds. Two cases seed
the example project, so they need `--scaffold` and a Bash grant:

```bash
claude plugin eval . --scaffold --allow-tools "Bash(python3:*)" --runs 3
```

The suite has not been run yet.

## Status

Prototype 0.2.0, December 2026. Explore is a preview; the shared layer is groundwork for the other
five verbs. Draft rules that need the author's judgment are marked "draft" in
`shared/graph-protocol.md`: the record types, who writes what, one evidence record per source, the tier
scale's direction, how a measured reading is rated, earned and borrowed confidence (including what
counts as support), who may raise a claim's score, facts about your own systems, reconciling with older
records and retiring accepted ones, who accepts a record, when evidence is rejected, who starts an epic,
accepted risks, features that others need, the checks on values, features, journeys, tests and
prerequisite loops, and the one-way-door warning. Headings, fields and links follow the V2 blueprint
(sections 6.6, 6.7); the 1 to 5 score, proposed records in the SoT, and epics as whole files are this
prototype's own. The example project is fictional: every person, company, and number in it is invented
to show the format.

## License

MIT. See [LICENSE](LICENSE).
