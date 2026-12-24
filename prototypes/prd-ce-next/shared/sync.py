#!/usr/bin/env python3
"""Copy the shared protocol and script into every skill, so each skill stands alone when shipped.

  python3 shared/sync.py            write the copies
  python3 shared/sync.py --check    exit 1 and name each missing or drifted copy

Edit the files in shared/, never the copies. Each copy is its source plus one marker line, so the
check is a plain comparison with what this script would write.

@implements P6-015 (prototype: one canonical protocol and script for six verbs)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Tuple

SHARED = ("graph-protocol.md", "scripts/sot_graph.py")


def generated(plugin: Path, rel: str) -> str:
    """The exact text of a copy: the source with a marker line on top (below a shebang)."""
    text = (plugin / "shared" / rel).read_text(encoding="utf-8")
    note = f"Generated from shared/{rel}. Edit it there, then run shared/sync.py."
    if rel.endswith(".md"):
        return f"<!-- {note} -->\n{text}"
    shebang, rest = text.split("\n", 1)
    return f"{shebang}\n# {note}\n{rest}"


def copies(plugin: Path) -> List[Tuple[Path, bytes]]:
    """Every copy there should be, with the bytes it should hold (always LF line ends)."""
    texts = {rel: generated(plugin, rel).encode("utf-8") for rel in SHARED}
    skills = sorted(p.parent for p in (plugin / "skills").glob("*/SKILL.md"))
    return [(skill / rel, texts[rel]) for skill in skills for rel in SHARED]


def drifted(plugin: Path) -> List[str]:
    out = []
    for path, text in copies(plugin):
        if not path.is_file():
            out.append(f"missing: {path.relative_to(plugin).as_posix()}")
        elif path.is_symlink() or path.read_bytes() != text:  # a link would not survive shipping
            out.append(f"drifted: {path.relative_to(plugin).as_posix()}")
    return out


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="sync.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    parser.add_argument("--plugin", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="plugin folder (default: the one this script is in)")
    args = parser.parse_args(argv)
    stale = drifted(args.plugin)
    if not copies(args.plugin):
        print(f"error: no skills/*/SKILL.md in {args.plugin}", file=sys.stderr)
        return 2
    if args.check:
        print("\n".join(stale) if stale else f"In sync: {len(copies(args.plugin))} copies")
        return 1 if stale else 0
    for path, text in copies(args.plugin):
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_symlink():
            path.unlink()  # writing through it would change the source
        path.write_bytes(text)
    print("\n".join(line.replace("drifted", "updated").replace("missing", "created") for line in stale)
          or "Nothing to do: every copy was in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())
