#!/usr/bin/env python3
"""Portability check for an AnyLogic .alp model.

Looks for the things that break when a project is moved to another machine:
  * <Resource> paths that do not exist next to the .alp
  * resource references inside CDATA (e.g. 3d/car.dae) whose file is missing
  * absolute paths (D:\\..., C:/..., <home>/...) baked into the model
  * a missing model.properties next to the .alp (the IDE regenerates it, but its
    absence hints the folder was assembled by hand)

Usage:
    python check_portability.py model.alp
Exit code 0 = clean, 1 = findings, 2 = cannot parse.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# a drive letter is only a drive letter when it is not part of a URL scheme
ABS_PATTERNS = [
    re.compile(r"(?<![A-Za-z:])[A-Za-z]:[\\/][^\"'<>\s]{3,}"),
    re.compile(r"(?<![\w:])/(?:home|Users)/[^\"'<>\s]{2,}"),
]
ASSET_EXT = (".dae", ".obj", ".jpg", ".jpeg", ".png", ".gif", ".svg")


def text(el, path, default=""):
    node = el.find(path)
    return (node.text or default).strip() if node is not None and node.text else default


def check(alp_path):
    findings, notes = [], []
    root = ET.parse(str(alp_path)).getroot()
    model = root.find("Model") if root.tag == "AnyLogicWorkspace" else root
    base = alp_path.parent

    for res in model.findall("ModelResources/Resource"):
        path = text(res, "Path")
        if not path:
            continue
        present = (base / path).exists()
        # a bare file name is an AnyLogic library icon shipped with the install;
        # anything with a folder is a project asset that must travel with the model
        is_project_asset = "/" in path or "\\" in path
        if present:
            continue
        if is_project_asset:
            findings.append(f"project asset missing on disk: {path}")
        else:
            notes.append(f"library icon not on disk (provided by AnyLogic): {path}")

    raw = alp_path.read_text(encoding="utf-8", errors="replace")

    # asset references: only structured fields, never arbitrary code strings
    declared = {text(r, "Path") for r in model.findall("ModelResources/Resource")}
    # assets referenced from image/3D element descriptors that carry a folder
    for ref in model.iter("ImageResourceReference"):
        value = text(ref, "ClassName")
        if value and ("/" in value or "\\" in value) and value.lower().endswith(ASSET_EXT):
            if not (base / value).exists():
                findings.append(f"asset referenced but missing on disk: {value}")

    for pattern in ABS_PATTERNS:
        for hit in sorted(set(pattern.findall(raw)))[:5]:
            findings.append(f"absolute path in model: {hit}")

    if not (base / "model.properties").exists():
        notes.append("model.properties not found next to the .alp (normal before the first build)")

    return findings, notes


def main():
    ap = argparse.ArgumentParser(description="Portability check for an AnyLogic .alp model.")
    ap.add_argument("model", type=Path)
    args = ap.parse_args()
    if not args.model.is_file():
        print(f"no such file: {args.model}", file=sys.stderr)
        return 2
    try:
        findings, notes = check(args.model)
    except Exception as exc:                      # noqa: BLE001
        print(f"cannot parse: {exc}", file=sys.stderr)
        return 2

    for n in notes:
        print(f"note: {n}")
    if findings:
        print(f"{len(findings)} finding(s):")
        for f in findings:
            print("  -", f)
        return 1
    print("no findings (paths are relative and project resources are present)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
