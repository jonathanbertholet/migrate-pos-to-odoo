import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
RUNNER = REPO / "scripts/migrate.py"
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
        for key in ("name", "sections", "statuses", "items", "counts", "links", "source"):
            self.assertEqual(data[key], checked_in[key], key)
        self.assertEqual(data["source"], {"profile": "normalized", "system": "Example POS"})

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
        self.assertEqual(data["source"], {"profile": "normalized", "system": "Source POS"})
        self.assertNotIn(name, html)
        index = (workspace / "output/documentation-index.md").read_text()
        self.assertIn("version is unconfirmed", index)
        self.assertIn("epos_printers.html", index)
        self.assertIn("appointments.html", index)
        self.assertNotIn("viva_com.html", index)
        self.assertNotIn("lightspeedhq.com", index)
        self.assertIn("systemes-certifies/sce-2-0", index)

    def test_recognizes_native_export_and_resumes_older_profile(self):
        export = self.root / "native-export"
        for original, relative in {
            "active-items.csv": "01 Catalog/active-items-native.csv",
            "archived-items.csv": "01 Catalog/archived-items.csv",
            "menu.csv": "02 POS Menu/carte-native.csv",
            "tables.csv": "03 Floor Plans/tables.csv",
        }.items():
            destination = export / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.demo / "source" / original, destination)
        tables = export / "03 Floor Plans/tables.csv"
        body = tables.read_text(encoding="utf-8").replace("source_table_reference", "lightspeed_table_reference")
        tables.write_text(body, encoding="utf-8")

        workspace = self.root / "native-run"
        invoke(RUNNER, "run", "--run-dir", workspace, "--source", export)
        plan_path = workspace / "output/import-plan.json"
        plan = read_json(plan_path)
        self.assertEqual(plan["source"]["profile"], "lightspeed-k-series")
        self.assertEqual(plan["source_errors"], [])
        self.assertEqual([stage["rows"] for stage in plan["stages"]], [2, 5, 2, 3])
        self.assertIn("lightspeedhq.com", (workspace / "output/documentation-index.md").read_text(encoding="utf-8"))
        before = {stage["key"]: (workspace / stage["file"]).read_bytes() for stage in plan["stages"]}

        config_path = workspace / "migration.json"
        config = read_json(config_path)
        del config["source"]["profile"]
        config_path.write_text(json.dumps(config), encoding="utf-8")
        invoke(RUNNER, "run", "--run-dir", workspace)
        resumed = read_json(plan_path)
        self.assertEqual(resumed["source"], plan["source"])
        self.assertEqual({stage["key"]: (workspace / stage["file"]).read_bytes() for stage in resumed["stages"]}, before)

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
        self.assertTrue(any("duplicate item key" in error for error in plan["source_errors"]))
        self.assertEqual([stage["key"] for stage in plan["stages"]], ["floors", "tables"])

    def test_normalized_source_preserves_identity_with_or_without_skus(self):
        workspace = self.root / "normalized"
        invoke(RUNNER, "run", "--run-dir", workspace, "--source-profile", "normalized", "--source-system", "Example POS")
        config_path = workspace / "migration.json"
        config = read_json(config_path)
        config["source"].update(currency="EUR", prices_include_tax=True, include_preparation_notes=False)
        config["target"].update(url="https://odoo.example.invalid", version="20.0", company_id="demo.company",
                                currency="EUR", prices_include_tax=True)
        config["mapping"]["taxes_by_department"] = {"Cafe": ["demo.default_tax"]}
        config["mapping"]["taxes_by_sku"] = {"source-101": ["demo.exception_tax"]}
        config["documentation"]["source_references"] = [{"title": "Example export guide", "url": "https://docs.example.invalid/export"}]
        config_path.write_text(json.dumps(config), encoding="utf-8")
        source = workspace / "source"
        items = source / "active-items.csv"
        items.write_text("item_key,sku,name,type,price,cost,department\n"
                         "source-101,,Toast,standard,5.00,1.00,Cafe\n"
                         "source-102,,Tea,item,2.50,0.40,Cafe\n"
                         "source-103,00027,Tart,item,4.00,0.70,Cafe\n", encoding="utf-8")
        (source / "archived-items.csv").write_text("item_key,name,price,cost,department\n", encoding="utf-8")
        (source / "menu.csv").write_text("screen,item_key\nBrunch,source-101\nBrunch,source-102\nBrunch,source-103\n",
                                         encoding="utf-8")
        (source / "tables.csv").write_text("floor,table_name,seats,shape,x_px,y_px,width_px,height_px,source_table_reference\n"
                                           "Dining,Patio 1,4,round,0,20,60,60,dining-01\n", encoding="utf-8")
        invoke(RUNNER, "run", "--run-dir", workspace)
        before_fields = {"products": "id,default_code,barcode", "pos-categories": "id,name", "floors": "id,name",
                         "tables": "id,floor_id/id,table_number"}
        plan = read_json(workspace / "output/import-plan.json")
        self.assertEqual(plan["source"], {"profile": "normalized", "system": "Example POS"})
        self.assertEqual(plan["source_errors"], [])
        index = (workspace / "output/documentation-index.md").read_text(encoding="utf-8")
        self.assertIn("https://docs.example.invalid/export", index)
        self.assertNotIn("lightspeedhq.com", index)
        self.assertEqual(read_dashboard(workspace)[1]["source"], plan["source"])
        for stage in plan["stages"]:
            (workspace / stage["before"]).write_text(before_fields[stage["key"]] + "\n", encoding="utf-8")
            shutil.copyfile(workspace / stage["file"], workspace / stage["after"])
        invoke(RUNNER, "run", "--run-dir", workspace)
        plan = read_json(workspace / "output/import-plan.json")
        self.assertTrue(all(stage["status"] == "verified" for stage in plan["stages"]))
        product = next(stage for stage in plan["stages"] if stage["key"] == "products")
        with (workspace / product["after"]).open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([row["default_code"] for row in rows], ["", "", "00027"])
        self.assertEqual(len({row["id"] for row in rows}), 3)
        self.assertEqual(rows[0]["taxes_id/id"], "demo.exception_tax")

        items.write_text(items.read_text().replace("00027", "00028"), encoding="utf-8")
        invoke(RUNNER, "run", "--run-dir", workspace)
        report = read_json(workspace / "output/verification.json")["stages"]["products"]
        self.assertEqual(report["differences"], [{"id": rows[2]["id"],
                                                 "fields": [{"field": "default_code", "expected": "00028", "actual": "00027"}]}])


if __name__ == "__main__":
    unittest.main()
