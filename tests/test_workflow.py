import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
RUNNER = REPO / "skills/lightspeed-to-odoo/scripts/migrate.py"
DEMO = REPO / "examples/demo.py"
DATA = re.compile(r'<script id="migration-data" type="application/json">(.*?)</script>', re.S)


def invoke(script, *arguments, check=True):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, arguments)],
                          text=True, capture_output=True, check=check)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_dashboard(directory):
    html = (directory / "migration-progress.html").read_text(encoding="utf-8")
    return html, json.loads(DATA.search(html)[1])


class WorkflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name).resolve()
        cls.demo = cls.root / "demo"
        invoke(DEMO, "--run-dir", cls.demo)

    def test_generated_dashboard_and_evidence(self):
        html, data = read_dashboard(self.demo)
        self.assertIn("Synthetic example", data["name"])
        self.assertIn('href="#materials"', html)
        self.assertIn('href="#migration"', html)
        self.assertNotIn("__MIGRATION_DATA__", html)
        by_id = {item["id"]: item for item in data["items"]}
        self.assertEqual(by_id["documentation"]["status"], "verified")
        self.assertEqual(by_id["production-access"]["section"], "planning")
        printer = by_id["printers"]
        self.assertEqual((printer["section"], printer["status"]), ("equipment", "waiting"))
        self.assertEqual({step["status"] for step in printer["steps"]}, {"verified", "ready", "waiting"})
        for entry in data["links"] + [step for item in data["items"] for step in item["steps"] if "link" in step]:
            path = (self.demo / entry["link"]).resolve()
            self.assertTrue(path.is_relative_to(self.demo) and path.is_file(), path)
        _, checked_in = read_dashboard(REPO / "examples/demo-report")
        for key in ("name", "sections", "statuses", "items", "counts", "links"):
            self.assertEqual(data[key], checked_in[key], key)

    def test_readbacks_detect_price_drift(self):
        report = read_json(self.demo / "output/verification.json")["stages"]
        plan = read_json(self.demo / "output/import-plan.json")["stages"]
        self.assertEqual([stage["status"] for stage in plan], ["verified", "in_progress", "verified", "verified"])
        self.assertEqual(report["products"]["matched"], 4)
        self.assertEqual(report["products"]["differences"][0]["fields"],
                         [{"field": "list_price", "expected": "3.20", "actual": "3.50"}])
        self.assertEqual(report["tables"]["matched"], 3)

    def test_documentation_before_export_and_escaped_name(self):
        workspace = self.root / "bootstrap"
        name = "Test </script><script>bad()</script>"
        invoke(RUNNER, "run", "--run-dir", workspace, "--name", name, "--modules", "printers,appointments,fiscal-belgium")
        html, data = read_dashboard(workspace)
        self.assertEqual(data["name"], name)
        self.assertNotIn(name, html)
        index = (workspace / "output/documentation-index.md").read_text()
        self.assertIn("version is unconfirmed", index)
        self.assertIn("epos_printers.html", index)
        self.assertIn("appointments.html", index)
        self.assertNotIn("viva_com.html", index)
        self.assertIn("systemes-certifies/sce-2-0", index)

    def test_unsupported_release_blocks_import_and_odoo_20_guidance(self):
        workspace = self.root / "older"
        shutil.copytree(self.demo, workspace)
        path = workspace / "migration.json"
        config = read_json(path)
        config["target"]["version"] = "19.0"
        path.write_text(json.dumps(config), encoding="utf-8")
        invoke(RUNNER, "run", "--run-dir", workspace)
        index = (workspace / "output/documentation-index.md").read_text()
        self.assertIn("Target 19.0", index)
        self.assertNotIn("/documentation/20.0/", index)
        self.assertTrue(all(stage["status"] == "waiting"
                            for stage in read_json(workspace / "output/import-plan.json")["stages"]))

    def test_duplicate_archive_stops_the_catalog_only(self):
        workspace = self.root / "overlap"
        shutil.copytree(self.demo, workspace)
        misplaced = workspace / "source/archived-items.csv"
        shutil.copyfile(workspace / "source/active-items.csv", misplaced)
        invoke(RUNNER, "run", "--run-dir", workspace)
        plan = read_json(workspace / "output/import-plan.json")
        self.assertTrue(any("duplicate SKU" in error for error in plan["source_errors"]))
        self.assertEqual([stage["key"] for stage in plan["stages"]], ["floors", "tables"])


if __name__ == "__main__":
    unittest.main()
