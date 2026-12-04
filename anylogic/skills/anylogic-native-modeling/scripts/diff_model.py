#!/usr/bin/env python3
"""Compare two AnyLogic .alp models object by object.

Intended for the workflow "save in the GUI, diff against the previous version" —
it tells you exactly which native objects were added, removed or changed, which is
how you learn an element's schema without guessing.

Objects are keyed by (tag, Name). For shared objects the text of every direct child
element is compared, so attribute-level edits show up as "child: old -> new".

Usage:
    python diff_model.py before.alp after.alp
    python diff_model.py before.alp after.alp --limit 5
Exit code 0 = identical, 1 = differences, 2 = cannot parse.
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def load(path):
    root = ET.parse(str(path)).getroot()
    return root.find("Model") if root.tag == "AnyLogicWorkspace" else root


def index(model):
    objects = {}
    for el in model.iter():
        name = el.findtext("Name")
        if not name:
            continue
        key = (el.tag, name.strip())
        objects.setdefault(key, el)
    return objects


def snapshot(el):
    snap = {}
    for child in el:
        if child.tag == "Points":
            pts = [(p.findtext("X"), p.findtext("Y")) for p in child.findall("Point")]
            snap["Points"] = f"{len(pts)} points"
        elif len(child) == 0:
            snap[child.tag] = (child.text or "").strip()
        else:
            snap[child.tag] = "<nested>"
    for attr, value in el.attrib.items():
        snap[f"@{attr}"] = value
    return snap


def main():
    ap = argparse.ArgumentParser(description="Object-level diff of two AnyLogic .alp models.")
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--limit", type=int, default=20, help="max changes printed per object (default 20)")
    args = ap.parse_args()

    for p in (args.before, args.after):
        if not p.is_file():
            print(f"no such file: {p}", file=sys.stderr)
            return 2
    try:
        before, after = index(load(args.before)), index(load(args.after))
    except Exception as exc:                      # noqa: BLE001
        print(f"cannot parse: {exc}", file=sys.stderr)
        return 2

    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    shared = sorted(set(before) & set(after))

    changed = []
    for key in shared:
        a, b = snapshot(before[key]), snapshot(after[key])
        diffs = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        if diffs:
            changed.append((key, diffs))

    print(f"added   : {len(added)}")
    for tag, name in added:
        print(f"   + {tag}: {name}")
    print(f"removed : {len(removed)}")
    for tag, name in removed:
        print(f"   - {tag}: {name}")
    print(f"changed : {len(changed)}")
    for (tag, name), diffs in changed:
        print(f"   ~ {tag}: {name}")
        for k, old, new in diffs[: args.limit]:
            print(f"       {k}: {old!r} -> {new!r}")
        if len(diffs) > args.limit:
            print(f"       ... {len(diffs) - args.limit} more")

    return 1 if (added or removed or changed) else 0


if __name__ == "__main__":
    sys.exit(main())
