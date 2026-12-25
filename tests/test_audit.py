import copy
import subprocess
import sys
import tempfile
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

class TestExitCodes(unittest.TestCase):
    def run_cli(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"audit.py"),*args],capture_output=True,text=True)
    def test_blocked_and_pass(self):
        self.assertEqual(self.run_cli(str(ROOT/"examples/inventory.json")).returncode,10)
        self.assertEqual(self.run_cli(str(ROOT/"examples/inventory-compliant.json")).returncode,0)
    def test_bad_usage_is_not_a_result(self):
        for args in ((),("a.json","--ouput","b"),("missing.json",)):
            r=self.run_cli(*args);self.assertEqual(r.returncode,3,args);self.assertEqual(r.stdout,"")
    def test_deeply_nested_input(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"deep.json";f.write_text("["*60000,encoding="utf-8")
            self.assertEqual(self.run_cli(str(f)).returncode,3)

if __name__=="__main__":unittest.main()
