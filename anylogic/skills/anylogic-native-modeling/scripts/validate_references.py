#!/usr/bin/env python3
"""Static reference check for an AnyLogic .alp model.

Verifies only rules that have been confirmed against real files:
  * lane connectors point at roads that exist, and at lanes that exist
  * stop lines cover a lane range that exists on their road
  * the traffic light references existing stop lines and has phases x lines states
  * CarSource / CarMoveTo reference roads that exist
  * CarSource.laneIndex is inside the forward lane count

It does NOT judge whether the topology makes sense, and a clean result is not
proof that the model runs.

Usage:
    python validate_references.py model.alp
Exit code 0 = no findings, 1 = findings, 2 = cannot parse.
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def text(el, path, default=""):
    node = el.find(path)
    return (node.text or default).strip() if node is not None and node.text else default


def load(path):
    root = ET.parse(str(path)).getroot()
    return root.find("Model") if root.tag == "AnyLogicWorkspace" else root


def as_int(value, fallback=None):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return fallback


def check(root):
    findings = []
    net = root.find(".//RoadNetwork")
    if net is None:
        return ["no <RoadNetwork> found"]

    roads = {text(r, "Name"): r for r in net.findall(".//Road")}
    road_by_id = {text(r, "Id"): text(r, "Name") for r in net.findall(".//Road")}
    stop_lines = {text(s, "Id"): text(s, "Name") for s in net.findall(".//RoadStopline")}

    # point lists — a 2-point list makes AnyLogic crash on open (Road.setPointList)
    for kind in ("Road", "LaneConnector"):
        for el in net.findall(f".//{kind}"):
            n = len(el.findall("Points/Point"))
            if n < 6 or n % 3:
                findings.append(
                    f"{text(el, 'Name')} ({kind}): {n} points — must be >= 6 and a multiple of 3 "
                    f"(see known-errors.md 1a)"
                )

    # lane connectors
    for lc in net.findall(".//LaneConnector"):
        name = text(lc, "Name")
        src_id, tgt_id = lc.get("SourceId"), lc.get("TargetId")
        if src_id not in road_by_id:
            findings.append(f"{name}: SourceId {src_id} does not match any road")
            continue
        if tgt_id not in road_by_id:
            findings.append(f"{name}: TargetId {tgt_id} does not match any road")
            continue
        src, tgt = roads[road_by_id[src_id]], roads[road_by_id[tgt_id]]
        s_lane = as_int(text(lc, "SourceLane"), -1)
        t_lane = as_int(text(lc, "TargetLane"), -1)
        s_count = as_int(text(src, "ForwardLanesCount"), 0)
        t_count = as_int(text(tgt, "BackwardLanesCount"), 0)
        if not 0 <= s_lane < max(s_count, 1):
            findings.append(f"{name}: SourceLane {s_lane} outside forward lanes of {road_by_id[src_id]} ({s_count})")
        if not 0 <= t_lane < max(t_count, 1):
            findings.append(f"{name}: TargetLane {t_lane} outside backward lanes of {road_by_id[tgt_id]} ({t_count})")

    # stop lines — walk the roads so the owning road is known without a parent map
    for parent in net.findall(".//Road"):
        road_name = text(parent, "Name")
        lanes = as_int(text(parent, "ForwardLanesCount"), 0) or as_int(text(parent, "BackwardLanesCount"), 0)
        for sl in parent.findall(".//RoadStopline"):
            name = text(sl, "Name")
            left = as_int(text(sl, "LeftLane"))
            right = as_int(text(sl, "RightLane"))
            if left is None or right is None:
                findings.append(f"{name}: LeftLane/RightLane missing")
                continue
            if left <= right:
                findings.append(f"{name}: LeftLane ({left}) must be greater than RightLane ({right})")
            if left > max(lanes, 1):
                findings.append(f"{name}: LeftLane {left} exceeds lane count {lanes} of {road_name}")

    # traffic light
    for tl in root.iter("TrafficLight"):
        name = text(tl, "Name")
        phases = len(tl.findall("Duration"))
        lines = [x.text for x in tl.findall("Line")]
        states = len(tl.findall("State"))
        for line in lines:
            if line not in stop_lines:
                findings.append(f"{name}: line {line} does not match any stop line id")
        if phases and lines and states != phases * len(lines):
            findings.append(
                f"{name}: {states} state rows for {phases} phases x {len(lines)} lines "
                f"(expected {phases * len(lines)})"
            )

    # car blocks
    aoc = root.find(".//ActiveObjectClasses/ActiveObjectClass")
    if aoc is not None:
        for b in aoc.findall("EmbeddedObjects/EmbeddedObject"):
            cls = text(b, "ActiveObjectClass/ClassName")
            name = text(b, "Name")
            params = {text(p, "Name"): p.find("Value") for p in b.findall("Parameters/Parameter")}
            road_param = params.get("road")
            if cls in ("CarSource", "CarMoveTo") and road_param is not None:
                road_name = (road_param.findtext("Code") or "").strip()
                if road_name and road_name not in roads:
                    findings.append(f"{name}: road '{road_name}' does not exist")
            if cls == "CarSource":
                lane_el = params.get("laneIndex")
                if lane_el is not None:
                    lane = as_int((lane_el.findtext("Code") or "").strip())
                    road_name = (params.get("road").findtext("Code") or "").strip() if params.get("road") is not None else ""
                    if lane is not None and road_name in roads:
                        fwd = as_int(text(roads[road_name], "ForwardLanesCount"), 0)
                        if lane >= max(fwd, 1):
                            findings.append(
                                f"{name}: laneIndex {lane} outside forward lanes of {road_name} ({fwd})"
                            )
    return findings


def main():
    ap = argparse.ArgumentParser(description="Static reference check for an AnyLogic .alp model.")
    ap.add_argument("model", type=Path)
    args = ap.parse_args()
    if not args.model.is_file():
        print(f"no such file: {args.model}", file=sys.stderr)
        return 2
    try:
        root = load(args.model)
    except Exception as exc:                      # noqa: BLE001
        print(f"cannot parse: {exc}", file=sys.stderr)
        return 2

    findings = check(root)
    if findings:
        print(f"{len(findings)} finding(s):")
        for f in findings:
            print("  -", f)
        return 1
    print("no findings (static reference check only — this does not prove the model runs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
