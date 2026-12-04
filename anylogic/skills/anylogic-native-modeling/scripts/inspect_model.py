#!/usr/bin/env python3
"""Read-only inventory of an AnyLogic .alp model.

Prints the native objects a human would see in the project tree: roads,
junction, lane connectors, stop lines, traffic lights, embedded library blocks,
parameters/variables and experiments.

Usage:
    python inspect_model.py model.alp
    python inspect_model.py model.alp --json

Exit code 0 on success, 2 if the file cannot be parsed.
"""
import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def text(el, path, default=""):
    node = el.find(path)
    return (node.text or default).strip() if node is not None and node.text else default


def load(path):
    try:
        root = ET.parse(str(path)).getroot()
        # the file wraps the model in <AnyLogicWorkspace><Model>...</Model>
        return root.find("Model") if root.tag == "AnyLogicWorkspace" else root
    except Exception as exc:                      # noqa: BLE001
        print(f"cannot parse {path}: {exc}", file=sys.stderr)
        sys.exit(2)


def collect(root, args_path=None):
    net = root.find(".//RoadNetwork")
    roads = []
    if net is not None:
        for r in net.findall(".//Road"):
            roads.append({
                "name": text(r, "Name"),
                "id": text(r, "Id"),
                "forward_lanes": text(r, "ForwardLanesCount"),
                "backward_lanes": text(r, "BackwardLanesCount"),
                "points": len(r.findall("Points/Point")),
            })

    stop_lines = [{
        "name": text(s, "Name"),
        "id": text(s, "Id"),
        "offset": text(s, "Offset"),
        "forward_side": text(s, "OnForwardSide"),
        "left_lane": text(s, "LeftLane"),
        "right_lane": text(s, "RightLane"),
    } for s in (net.findall(".//RoadStopline") if net is not None else [])]

    connectors = [{
        "name": text(c, "Name"),
        "source_id": c.get("SourceId", ""),
        "target_id": c.get("TargetId", ""),
        "source_lane": text(c, "SourceLane"),
        "target_lane": text(c, "TargetLane"),
    } for c in (net.findall(".//LaneConnector") if net is not None else [])]

    lights = []
    for tl in root.iter("TrafficLight"):
        lights.append({
            "name": text(tl, "Name"),
            "phases": len(tl.findall("Duration")),
            "lines": [x.text for x in tl.findall("Line")],
            "state_rows": len(tl.findall("State")),
        })

    blocks = {}
    variables = []
    aoc = root.find(".//ActiveObjectClasses/ActiveObjectClass")
    if aoc is not None:
        for b in aoc.findall("EmbeddedObjects/EmbeddedObject"):
            cls = text(b, "ActiveObjectClass/ClassName")
            blocks.setdefault(cls, []).append(text(b, "Name"))
        for v in aoc.findall("Variables/Variable"):
            kind = v.get("Class", "")
            value = text(v, "Properties/InitialValue/Code") or text(v, "Properties/DefaultValue/Code")
            variables.append({"kind": kind, "name": text(v, "Name"), "value": value})

    experiments = []
    for e in root.findall("Experiments/SimulationExperiment"):
        mtp = e.find("ModelTimeProperties")
        experiments.append({
            "name": text(e, "Name"),
            "stop_option": text(mtp, "StopOption") if mtp is not None else "",
            "final_time": text(mtp, "FinalTime") if mtp is not None else "",
        })

    resources = [{
        "path": text(r, "Path"),
        "location": text(r, "Location"),
    } for r in root.findall("ModelResources/Resource")]

    return {
        "model_name": text(root, "Name"),
        "sha256": hashlib.sha256(Path(args_path).read_bytes()).hexdigest() if args_path else "",
        "roads": roads,
        "stop_lines": stop_lines,
        "lane_connectors": connectors,
        "traffic_lights": lights,
        "blocks": blocks,
        "variables": variables,
        "experiments": experiments,
        "resources": resources,
    }


def report(info):
    print(f"model          : {info['model_name']}")
    print(f"sha256         : {info['sha256'][:16]}…")
    print(f"roads          : {len(info['roads'])}")
    for r in info["roads"]:
        print(f"   {r['name']:<14} fwd={r['forward_lanes']} bwd={r['backward_lanes']} pts={r['points']}")
    print(f"stop lines     : {len(info['stop_lines'])}")
    for s in info["stop_lines"]:
        try:
            span = f"[{int(s['right_lane'])}..{int(s['left_lane']) - 1}]"
        except (TypeError, ValueError):
            span = f"[{s['right_lane']}..{s['left_lane']}]"
        print(f"   {s['name']:<14} offset={s['offset']:<10} lanes{span}")
    print(f"lane connectors: {len(info['lane_connectors'])}")
    for t in info["traffic_lights"]:
        print(f"traffic light  : {t['name']} phases={t['phases']} lines={len(t['lines'])}")
    print("blocks         :")
    for cls, names in sorted(info["blocks"].items()):
        print(f"   {cls:<12} x{len(names):<3} {', '.join(names[:4])}{' ...' if len(names) > 4 else ''}")
    print("variables      :")
    for v in info["variables"]:
        print(f"   {v['kind']:<14} {v['name']:<14} = {v['value']}")
    print("experiments    :")
    for e in info["experiments"]:
        print(f"   {e['name']:<12} stop='{e['stop_option']}' final={e['final_time']}")
    print(f"resources      : {len(info['resources'])}")
    for r in info["resources"]:
        print(f"   {r['path']} ({r['location']})")


def main():
    ap = argparse.ArgumentParser(description="Read-only inventory of an AnyLogic .alp model.")
    ap.add_argument("model", type=Path, help="path to the .alp file")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of a text report")
    args = ap.parse_args()

    if not args.model.is_file():
        print(f"no such file: {args.model}", file=sys.stderr)
        return 2

    info = collect(load(args.model), args.model)
    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        report(info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
