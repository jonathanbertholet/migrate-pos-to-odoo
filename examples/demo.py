#!/usr/bin/env python3
"""Generate a complete fictional migration dashboard and its local evidence files."""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "lightspeed-to-odoo" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from migrate import defaults, write_csv, write_json, write_text


NAME = "Harbor Bistro · Synthetic example"
BEFORE_FIELDS = {
    "pos-categories": ["id", "name"],
    "products": ["id", "default_code", "barcode"],
    "floors": ["id", "name"],
    "tables": ["id", "floor_id/id", "table_number"],
}
SOURCE = {
    "active-items.csv": (
        ["sku", "name", "type", "price", "cost", "department", "price_mode"],
        [
            ["001", "House espresso", "item", "3.20", "0.75", "Drinks", "fixed"],
            ["002", "Market toast", "item", "8.50", "2.90", "Food", "fixed"],
            ["003", "Guest roast tasting", "item", "", "1.20", "Drinks", "manual"],
            ["004", "Extra oat milk", "modifier", "0.45", "0.18", "Drinks", "fixed"],
        ],
    ),
    "archived-items.csv": (
        ["sku", "name", "price", "cost", "department"],
        [["099", "Winter special", "7.20", "2.30", "Food"]],
    ),
    "menu.csv": (
        ["menu", "screen", "position", "sku", "button"],
        [
            ["Service", "Coffee", 1, "001", "Espresso"],
            ["Service", "Coffee", 2, "003", "Guest roast"],
            ["Service", "Lunch", 1, "002", "Toast"],
        ],
    ),
    "tables.csv": (
        ["floor", "table_name", "seats", "shape", "x_px", "y_px", "width_px", "height_px", "lightspeed_table_reference"],
        [
            ["Dining Room", "1", 2, "square", 80, 48, 72, 72, "demo-room-1"],
            ["Dining Room", "2", 4, "rectangle", 192, 48, 104, 72, "demo-room-2"],
            ["Patio", "P1", 2, "round", 80, 48, 72, 72, "demo-patio-1"],
        ],
    ),
    "production-instructions.csv": (
        ["instruction", "selection_type", "choice_order", "choice"],
        [["Preparation", "multiple", 1, "No garnish"], ["Preparation", "multiple", 2, "Sauce on the side"]],
    ),
}


def run(root, *args):
    subprocess.run([sys.executable, "-B", str(SCRIPTS / "migrate.py"), args[0], "--run-dir", str(root), *args[1:]],
                   check=True, stdout=subprocess.DEVNULL)


def build_demo(root):
    if root.exists() and any(root.iterdir()):
        raise ValueError("Use an empty directory for the fictional demo")
    root.mkdir(parents=True, exist_ok=True)
    for filename, (fields, rows) in SOURCE.items():
        write_csv(root / "source" / filename, fields, [dict(zip(fields, row)) for row in rows])
    config = defaults(NAME, "harbor_bistro", None, "https://harbor-bistro.example.invalid")
    config["source"].update(currency="EUR", prices_include_tax=True)
    config["target"].update(company_id="demo.bistro_company", version="20.0", currency="EUR", prices_include_tax=True)
    config["mapping"].update(
        taxes_by_department={"Food": ["demo.food_tax"], "Drinks": ["demo.drinks_tax"]},
        routing_by_department={"Food": "Kitchen tickets", "Drinks": "Bar tickets"},
    )
    config["documentation"]["extra_modules"] = ["preparation", "printers", "payments", "viva", "appointments"]
    write_json(root / "migration.json", config)
    run(root, "run")
    plan = json.loads((root / "output/import-plan.json").read_text(encoding="utf-8"))
    for stage in plan["stages"]:
        key = stage["key"]
        write_csv(root / stage["before"], BEFORE_FIELDS[key], [])
        # For this fictional demo, build simulated target exports and introduce one drift.
        with (root / stage["file"]).open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
        if key == "products":
            espresso = next(row for row in rows if row["default_code"] == "001")
            espresso["list_price"] = "3.50"
        write_csv(root / stage["after"], reader.fieldnames, rows)

    write_text(root / "evidence/vendor-docs.md", "# Assumed migration decisions for this example\n\n"
               "Harbor Bistro is fictional. Odoo 20 restaurant POS, preparation printing and Viva.com "
               "are selected to illustrate a module-scoped reference list. See the linked vendor index.\n")
    write_text(root / "evidence/printer-routing.md", "# Fictional printer routing\n\n"
               "Kitchen tickets receive food. Bar tickets receive drinks. This evidence is simulated. "
               "The network and printer are both waiting on a site check in the example.\n")

    run(root, "record", "--task", "documentation", "--status", "verified",
        "--summary", "Example module profile selected and decisions recorded.", "--evidence", "evidence/vendor-docs.md")
    run(root, "record", "--task", "printers", "--status", "waiting",
        "--summary", "The site needs to confirm the printer address and physical output.")
    run(root, "record", "--task", "printers", "--check", "routes", "--status", "verified",
        "--summary", "Matched the two printer routes in the simulated readback.", "--evidence", "evidence/printer-routing.md")
    run(root, "record", "--task", "printers", "--check", "receipt", "--status", "ready",
        "--summary", "Compare the saved receipt template with the source preview in Odoo.")
    run(root, "record", "--task", "printers", "--check", "output", "--status", "waiting",
        "--summary", "Check the kitchen ticket on the deployed printer after pairing.")
    run(root, "record", "--task", "appointments", "--status", "discussion",
        "--summary", "Confirm whether the patio should accept public bookings.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, default=Path("runs/demo"))
    args = parser.parse_args()
    root = args.run_dir.resolve()
    try:
        build_demo(root)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Demo: {error}\n")
    print(root / "migration-progress.html")


if __name__ == "__main__":
    main()
