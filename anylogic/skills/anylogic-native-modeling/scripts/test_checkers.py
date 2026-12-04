#!/usr/bin/env python3
"""Exercise inherited ALP checkers on disposable mutations, never the source."""
import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
import os

SCRIPTS = Path(__file__).resolve().parent

class CheckerTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.source = FIXTURE
        self.before = hashlib.sha256(FIXTURE.read_bytes()).digest()
        self.addCleanup(lambda: self.assertEqual(self.before, hashlib.sha256(FIXTURE.read_bytes()).digest()))
        self.path = Path(scratch.name) / "test.alp"
        shutil.copyfile(FIXTURE, self.path)
        for asset in ET.parse(FIXTURE).findall(".//ModelResources/Resource/Path"):
            path = Path(asset.text or "")
            if path.is_absolute() or path.drive or ".." in path.parts:
                continue
            if (FIXTURE.parent / path).is_file():
                (self.path.parent / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(FIXTURE.parent / path, self.path.parent / path)

    def mutate(self, action):
        t = ET.parse(self.path)
        action(t.getroot())
        t.write(self.path, encoding="utf-8", xml_declaration=True)

    def call(self, script, *paths, rc, contains=None):
        p = subprocess.run([sys.executable, "-B", str(SCRIPTS / (script + ".py")), *map(str, paths)],
                           capture_output=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=20)
        self.assertEqual(p.returncode, rc, p.stdout + p.stderr)
        if contains:
            self.assertIn(contains, p.stdout + p.stderr)

    def test_valid_static_control(self):
        self.call("inspect_model", self.path, "--json", rc=0, contains='"roads"')
        self.call("validate_references", self.path, rc=0)
        self.call("check_portability", self.path, rc=0)
        self.call("diff_model", self.path, self.source, rc=0)

    def test_inspect_rejects_truncated_xml(self):
        self.path.write_text("<AnyLogicWorkspace>", encoding="utf-8")
        self.call("inspect_model", self.path, rc=2)

    def test_dangling_lane_reference(self):
        self.mutate(lambda r: r.find(".//LaneConnector").set("SourceId", "missing-id"))
        self.call("validate_references", self.path, rc=1, contains="does not match any road")

    def test_lane_out_of_range(self):
        self.mutate(lambda r: setattr(r.find(".//LaneConnector/SourceLane"), "text", "999"))
        self.call("validate_references", self.path, rc=1, contains="outside forward lanes")

    def test_invalid_connector_geometry(self):
        self.mutate(lambda r: r.find(".//LaneConnector/Points").clear())
        self.call("validate_references", self.path, rc=1, contains="points")

    def test_invalid_signal_state_count(self):
        def mutate(r):
            signal = r.find(".//TrafficLight")
            signal.remove(signal.find("State"))
        self.mutate(mutate)
        self.call("validate_references", self.path, rc=1, contains="state rows")

    def test_missing_relative_resource(self):
        self.mutate(lambda r: setattr(r.find(".//ModelResources/Resource/Path"), "text", "3d/nonexistent-c0.dae"))
        self.call("check_portability", self.path, rc=1, contains="project asset missing")

    def test_visible_diff_reports_road_change(self):
        self.mutate(lambda r: setattr(r.find(".//Road/Name"), "text", "c0_mutated_road"))
        self.call("diff_model", self.source, self.path, rc=1, contains="c0_mutated_road")

    @unittest.expectedFailure
    def test_duplicate_road_id_is_detected(self):
        self.mutate(lambda r: setattr(r.find(".//RoadNetwork/Id"), "text", r.find(".//Road/Id").text))
        self.call("validate_references", self.path, rc=1, contains="duplicate")

    @unittest.expectedFailure
    def test_invalid_flow_connector_endpoint_is_detected(self):
        self.mutate(lambda r: r.find(".//Connector/Target").clear())
        self.call("validate_references", self.path, rc=1)

    @unittest.expectedFailure
    def test_same_count_point_change_is_not_silent(self):
        self.mutate(lambda r: setattr(r.find(".//Road/Points/Point/X"), "text", "100000"))
        self.call("diff_model", self.source, self.path, rc=1)

    @unittest.expectedFailure
    def test_earlier_repeated_state_change_is_not_silent(self):
        self.mutate(lambda r: setattr(r.find(".//TrafficLight/State"), "text", "INVALID"))
        self.call("diff_model", self.source, self.path, rc=1)

    @unittest.expectedFailure
    def test_missing_bare_local_asset_is_detected(self):
        self.mutate(lambda r: setattr(r.find(".//ModelResources/Resource/Path"), "text", "nonexistent-c0.dae"))
        self.call("check_portability", self.path, rc=1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path, help="statically clean road-traffic ALP with sibling assets")
    FIXTURE = parser.parse_args().fixture.resolve(strict=True)
    unittest.main(argv=[sys.argv[0]], verbosity=2)
