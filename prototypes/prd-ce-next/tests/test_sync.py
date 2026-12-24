"""Tests for shared/sync.py: every skill carries an exact copy of the shared protocol and script.

@verifies P6-015 (prototype: one canonical protocol and script for six verbs)
"""
from __future__ import annotations

import shutil
import subprocess
import sys

import pytest

from graph_helpers import PLUGIN


def sync(plugin, *args):
    return subprocess.run([sys.executable, str(PLUGIN / "shared" / "sync.py"), "--plugin", str(plugin), *args],
                          capture_output=True, text=True)


@pytest.fixture
def plugin(tmp_path):
    shutil.copytree(PLUGIN / "shared", tmp_path / "shared")
    for verb in ("explore", "shape"):
        (tmp_path / "skills" / verb).mkdir(parents=True)
        (tmp_path / "skills" / verb / "SKILL.md").write_text("x", encoding="utf-8")
    (tmp_path / "skills" / "notes").mkdir()  # no SKILL.md, so not a skill
    return tmp_path


def test_the_committed_copies_are_in_sync():
    out = sync(PLUGIN, "--check")
    assert out.returncode == 0, out.stdout


def test_check_names_each_missing_copy_and_sync_writes_them(plugin):
    out = sync(plugin, "--check")
    assert out.returncode == 1
    assert out.stdout.splitlines() == [f"missing: skills/{v}/{f}" for v in ("explore", "shape")
                                       for f in ("graph-protocol.md", "scripts/sot_graph.py")]
    assert not (plugin / "skills" / "shape" / "scripts").exists()  # --check never writes
    assert sync(plugin).returncode == 0
    assert sync(plugin, "--check").returncode == 0
    assert not (plugin / "skills" / "notes" / "graph-protocol.md").exists()


@pytest.mark.parametrize("edited", ["skills/shape/graph-protocol.md", "skills/explore/scripts/sot_graph.py"])
def test_check_names_a_copy_edited_by_hand(plugin, edited):
    sync(plugin)
    path = plugin / edited
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    out = sync(plugin, "--check")
    assert out.returncode == 1 and out.stdout.split() == ["drifted:", edited]


def test_a_shared_edit_makes_every_copy_drift(plugin):
    sync(plugin)
    source = plugin / "shared" / "graph-protocol.md"
    source.write_text(source.read_text(encoding="utf-8") + "\nnew rule\n", encoding="utf-8")
    assert sync(plugin, "--check").stdout.count("drifted") == 2


def test_the_marker_keeps_the_shebang_first(plugin):
    sync(plugin)
    script = plugin / "skills" / "shape" / "scripts" / "sot_graph.py"
    lines = script.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "#!/usr/bin/env python3" and "Generated from shared/scripts/sot_graph.py" in lines[1]
    assert subprocess.run([sys.executable, str(script), "--help"], capture_output=True).returncode == 0


def test_a_linked_or_reformatted_copy_has_drifted_and_the_source_is_never_touched(plugin):
    sync(plugin)
    source = plugin / "shared" / "graph-protocol.md"
    before = source.read_bytes()
    linked, windows = plugin / "skills/shape/graph-protocol.md", plugin / "skills/explore/scripts/sot_graph.py"
    linked.unlink()
    linked.symlink_to(source)
    windows.write_bytes(windows.read_bytes().replace(b"\n", b"\r\n"))
    assert sync(plugin, "--check").stdout.count("drifted") == 2
    assert sync(plugin).returncode == 0 and sync(plugin, "--check").returncode == 0
    assert source.read_bytes() == before and not linked.is_symlink()


def test_a_folder_with_no_skills_is_not_in_sync(tmp_path):
    shutil.copytree(PLUGIN / "shared", tmp_path / "shared")
    out = sync(tmp_path, "--check")
    assert out.returncode == 2 and "no skills" in out.stderr
