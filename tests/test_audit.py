import copy
import json
import unittest
from pathlib import Path
from audit import audit, read_json

ROOT=Path(__file__).resolve().parents[1]

class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.inv=read_json(ROOT/"examples/inventory-compliant.json")
    def test_report_fixture(self):
        report=audit(read_json(ROOT/"examples/inventory.json"))
        self.assertEqual((report["total"],report["passed"],report["blocked"]),(6,2,4))
        self.assertEqual(report["decision"],"BLOCK")
    def test_pass(self):
        self.assertEqual(audit(self.inv)["decision"],"PASS")
    def test_fixed_but_public_blocks(self):
        self.inv["assets"][0]["reachability"]="internet"
        self.assertIn("PUBLIC_MANAGEMENT_PATH",audit(self.inv)["assets"][0]["reasons"])
    def test_restricted_but_affected_blocks(self):
        self.inv["assets"][0]["patch_status"]="affected"
        self.assertIn("PATCH_NOT_VERIFIED_FIXED",audit(self.inv)["assets"][0]["reasons"])
    def test_missing_evidence_blocks(self):
        self.inv["assets"][0]["patch_evidence"]=None
        self.assertIn("MISSING_PATCH_EVIDENCE",audit(self.inv)["assets"][0]["reasons"])
    def test_unknown_never_passes(self):
        self.inv["assets"][0]["reachability"]="unverified"
        self.inv["assets"][0]["patch_status"]="unknown"
        self.assertEqual(audit(self.inv)["decision"],"BLOCK")
    def test_missing_log_review_blocks(self):
        self.inv["assets"][0]["logging_review"]="pending"
        self.assertIn("LOG_REVIEW_PENDING",audit(self.inv)["assets"][0]["reasons"])
    def test_bad_input(self):
        self.inv["assets"].append(copy.deepcopy(self.inv["assets"][0]))
        with self.assertRaises(ValueError):audit(self.inv)
    def test_no_silent_empty_inventory(self):
        self.inv["assets"]=[]
        with self.assertRaises(ValueError):audit(self.inv)
    def test_invalid_enum(self):
        self.inv["assets"][0]["patch_status"]="probably_ok"
        with self.assertRaises(ValueError):audit(self.inv)

if __name__=="__main__":unittest.main()
