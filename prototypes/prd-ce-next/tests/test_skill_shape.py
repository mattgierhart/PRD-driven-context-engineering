"""House rules for every skill folder: size, wording, links, and synced copies.

New verbs are picked up by their folder; nothing here needs editing when one is added.

@verifies P6-015 (prototype: one shape for all six verbs)
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from graph_helpers import PLUGIN

SKILLS = sorted(p.parent for p in (PLUGIN / "skills").glob("*/SKILL.md"))
PLAYBOOKS = sorted((PLUGIN / "skills").glob("*/playbooks/*.md"))
DESCRIPTION_LIMIT, BODY_WORDS, PLAYBOOK_WORDS, MATT_COMMENTS = 330, 950, 1700, 4
PROTOCOL_WORDS = 2400

V1_SKILL = re.compile(r"\b(?:prd-v\d\d|ghm)-[a-z]")
V1_STAGE = re.compile(r"\bv(?:0\.\d+|1\.0)\b")
HOME_PATH = re.compile(r"/(?:Users|home)/\w|[A-Z]:\\Users\\")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def name(path: Path) -> str:
    return path.relative_to(PLUGIN / "skills").as_posix()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def split_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Top-level `key: value` pairs and the body. Rejects what a YAML parser would choke on."""
    match = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    assert match, "no frontmatter block"
    fields: Dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line[0] in " #":
            continue  # nested values such as metadata, or a comment
        key, sep, value = line.partition(":")
        assert sep and re.fullmatch(r"[a-z][a-z-]*", key), f"not a key: {line!r}"
        assert key not in fields, f"{key} is set twice"
        value = value.strip()
        if value[:1] not in ('"', "'", ""):
            assert ": " not in value and " #" not in value, f"quote the value of {key}: it holds ': ' or ' #'"
        fields[key] = value.strip("\"'")
    return fields, match.group(2)


def broken_links(path: Path) -> List[str]:
    targets = [t for t in LINK.findall(read(path)) if not re.match(r"[a-z]+:|#", t)]
    return [t for t in targets if not (path.parent / t.split("#")[0]).exists()]


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_front_door(skill):
    fields, body = split_frontmatter(read(skill / "SKILL.md"))
    assert fields["name"] == skill.name
    assert 0 < len(fields["description"]) <= DESCRIPTION_LIMIT, len(fields["description"])
    assert len(body.split()) <= BODY_WORDS, len(body.split())
    assert "—" not in read(skill / "SKILL.md")
    assert broken_links(skill / "SKILL.md") == []


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_front_door_links_every_playbook(skill):
    linked = {t for t in LINK.findall(read(skill / "SKILL.md")) if t.startswith("playbooks/")}
    assert linked == {p.relative_to(skill).as_posix() for p in skill.glob("playbooks/*.md")}


@pytest.mark.parametrize("playbook", PLAYBOOKS, ids=name)
def test_playbook(playbook):
    text = read(playbook)
    assert len(text.split()) <= PLAYBOOK_WORDS, len(text.split())
    assert "—" not in text
    assert V1_SKILL.findall(text) == [] and V1_STAGE.findall(text) == []
    assert len(re.findall(r"<!--\s*MATT\b", text)) <= MATT_COMMENTS
    assert broken_links(playbook) == []


def test_protocol_stays_small_enough_to_load():
    text = read(PLUGIN / "shared" / "graph-protocol.md")
    assert len(text.split()) <= PROTOCOL_WORDS, len(text.split())
    assert "—" not in text


def test_the_protocol_and_the_script_give_one_fix_for_a_retired_link():
    said = " ".join(read(PLUGIN / "shared" / "graph-protocol.md").split())
    for words in ("against what replaced the old record", "change what no longer holds, then link the new one"):
        assert words in said and words in read(PLUGIN / "shared" / "scripts" / "sot_graph.py")
    assert "| **Shape** (all `designed-for →` the Target rule) |" in said


def test_explore_answers_the_question_before_it_names_a_record():
    report = re.search(r"```\n(.*?)```", read(PLUGIN / "skills" / "explore" / "SKILL.md"), re.S).group(1)
    assert report.startswith("Short answer: ") and "ID" not in report.splitlines()[0].replace("no IDs", "")


def test_no_home_paths():
    files = [p for p in PLUGIN.rglob("*") if p.suffix in {".md", ".py", ".json", ".yaml", ".sh"}
             and not {"tests", "results"} & set(p.relative_to(PLUGIN).parts)]  # results: what an eval run leaves
    assert [p.relative_to(PLUGIN).as_posix() for p in files if HOME_PATH.search(read(p))] == []


def test_generated_copies_are_in_sync():
    import importlib.util
    spec = importlib.util.spec_from_file_location("sync", PLUGIN / "shared" / "sync.py")
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)
    assert sync.drifted(PLUGIN) == []


def test_the_rules_catch_what_they_should():
    assert V1_SKILL.search("see prd-v01-problem-framing") and V1_SKILL.search("ghm-harvest")
    assert V1_STAGE.search("at v0.3") and V1_STAGE.search("v1.0") and not V1_STAGE.search("v2 and 1.0")
    assert HOME_PATH.search("/home/" + "someone/x") and not HOME_PATH.search("the home page")
    with pytest.raises(AssertionError):
        split_frontmatter("---\nname: x\ndescription: Use: this\n---\nbody")


def test_git_ignores_no_skill_file():
    """A rule meant for build output once hid a whole skill, and `git add` said nothing."""
    names = [p.relative_to(PLUGIN).as_posix() for p in (PLUGIN / "skills").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    names += [f"skills/{verb}/SKILL.md" for verb in ("explore", "shape", "decide", "build", "learn", "check")]
    try:
        inside = subprocess.run(["git", "rev-parse"], cwd=PLUGIN, capture_output=True).returncode == 0
    except FileNotFoundError:
        inside = False
    if not inside:
        pytest.skip("not in a git checkout")
    out = subprocess.run(["git", "check-ignore", "--no-index", "--stdin"], cwd=PLUGIN, input="\n".join(names),
                         capture_output=True, text=True).stdout
    assert out == ""


@pytest.mark.parametrize("path", sorted((PLUGIN / "evals").glob("*/graders/*.md")) + sorted((PLUGIN / "evals").glob("*/prompt.md")),
                         ids=lambda p: "/".join(p.parts[-3:]))
def test_the_eval_runner_can_read_every_file(path):
    """It ends the header at the first `---` it meets, even inside a pattern, and then the whole case fails to load."""
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    header = text[4:].split("---", 1)[0]
    assert header.endswith("\n"), "a `---` inside the header; write it as -{3}"
    assert "\ntype: " in "\n" + header or path.name == "prompt.md"
