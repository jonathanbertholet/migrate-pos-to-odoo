#!/usr/bin/env python3
"""Build, refresh, and verify a restaurant POS migration to Odoo."""

import argparse
import csv
import fcntl
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from plan import catalog_plan, checked_id, collisions, comparable, floor_plan, read_target, verify
from source import (LIGHTSPEED, NORMALIZED, SOURCE_PROFILES, MigrationError, infer_source_profile,
                    read_items, read_menu, read_notes, read_tables, source_files, source_profile, source_system)
from vendor_docs import reference_index, supports_odoo


ASSET = Path(__file__).resolve().parents[1] / "assets" / "dashboard.html"
SECTIONS = {
    "planning": "Scope and documentation", "export": "Source export", "imports": "Import and verification",
    "configuration": "Site configuration", "equipment": "Equipment and connections",
}
STATUSES = {
    "verified": "Verified", "ready": "Ready now", "in_progress": "In progress",
    "waiting": "Waiting", "discussion": "For discussion", "pending": "Pending",
    "excluded": "Out of scope",
}
LIVE_TASKS = {
    "documentation": ("Review vendor documentation", "planning",
                      "Confirm the installed and planned modules, read their official guides, and record the migration decisions."),
    "production-access": ("Production database access", "planning",
                          "Confirm activation of the existing database, any trial expiry, and coverage of the required apps."),
    "target": ("Odoo company and register", "configuration",
               "Confirm target version, company, restaurant mode, register assignment and active session constraints."),
    "menu": ("Live menu and availability", "configuration",
             "Compare the active register’s screens, tile order and availability to the menu crosswalk."),
    "layout": ("Floor layout and table aliases", "configuration",
               "Compare the live floor shapes, spacing and labels with the source layout and table crosswalk."),
    "taxes": ("Taxes and service presets", "configuration",
              "Confirm on-premises and takeaway handling against source evidence, including any exceptions."),
    "modifiers": ("Modifiers, combos and open prices", "configuration",
                  "Use observed parent items, prices and modifiers. Record native differences and decisions."),
    "preparation": ("Preparation and notes", "configuration",
                    "Match route assignments, instructions and course settings to the source."),
    "receipts": ("Receipt branding and settings", "configuration",
                 "Match receipt text, business contact details and the approved artwork."),
    "staff": ("Employee access and permissions", "configuration",
              "Map the active roster to approved roles and record permission differences."),
    "loyalty": ("Discounts, gift cards and loyalty", "configuration",
                "Check active source programs and the scope of any transferable balances."),
    "appointments": ("Reservations and communications", "configuration",
                     "Capture booking scope, hours, resources and the approved customer communication."),
    "margin": ("Representative margin comparison", "configuration",
               "Compare the same SKU, net sale and recorded cost against a source report if available."),
    "printers": ("Receipt, kitchen and bar printers", "equipment",
                 "Record supported models, printer endpoints, route settings and physical output."),
    "cash-drawer": ("Cash drawer", "equipment",
                     "Record the supported connection and verify the intended opening behavior on site."),
    "devices": ("Registers and local network", "equipment",
                  "Identify the deployed devices, OS, browser and required LAN or IoT connection."),
    "payments": ("Payment terminal integration", "equipment",
                 "Confirm selected provider, merchant provisioning, device compatibility and connection."),
    "fiscal": ("Fiscal equipment and reporting", "equipment",
               "Confirm the applicable setup with the owner and vendor before enabling fiscal processing."),
}


def atomic_write(path, writer):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=path.parent,
                                         prefix=".migration-", delete=False) as handle:
            temporary = Path(handle.name)
            writer(handle)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def write_text(path, value):
    atomic_write(path, lambda handle: handle.write(value))


def write_json(path, value):
    write_text(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def read_json(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def write_csv(path, fields, rows):
    def save(handle):
        writer = csv.DictWriter(handle, fieldnames=list(fields))
        writer.writeheader()
        writer.writerows(rows)
    atomic_write(path, save)


def defaults(name, namespace, source_path, target_url):
    return {
        "schema": 1,
        "name": name,
        "namespace": namespace,
        "documentation": {"extra_modules": []},
        "source": {
            "path": str(source_path) if source_path else "source",
            "profile": NORMALIZED,
            "menu": "", "include_archived": True, "catalog_only": False,
            "include_floors": True, "include_preparation_notes": True,
            "currency": "", "prices_include_tax": None,
        },
        "target": {
            "url": target_url or "", "version": "", "company_id": "",
            "currency": "", "prices_include_tax": None,
        },
        "mapping": {
            "taxes_by_department": {}, "taxes_by_sku": {}, "routing_by_department": {},
            "category_ids": {}, "product_ids": {}, "floor_ids": {}, "table_ids": {},
            "table_numbers": {}, "manual_prices": {},
            "include_off_menu": False, "accept_menu_order_difference": False,
        },
    }


def check_config(config):
    if not isinstance(config, dict) or config.get("schema") != 1:
        raise MigrationError("Unsupported migration.json schema")
    if not isinstance(config["name"], str) or not config["name"].strip():
        raise MigrationError("Supply a restaurant name")
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", config["namespace"]):
        raise MigrationError("Use a short namespace with lowercase letters, digits and underscores")
    source_system(config["source"])
    for name in ("source", "target"):
        company = config[name]
        currency = company["currency"]
        if currency and not re.fullmatch(r"[A-Z]{3}", currency):
            raise MigrationError(f"{name}.currency: use a three-letter currency code")
        if company["prices_include_tax"] is not None and type(company["prices_include_tax"]) is not bool:
            raise MigrationError(f"{name}.prices_include_tax: expected true, false or null")
    url = config["target"]["url"]
    if config["target"]["company_id"]:
        checked_id(config["target"]["company_id"], "target.company_id")
    if url:
        address = urlsplit(url)
        if (address.scheme != "https" or not address.hostname or address.username is not None
                or address.password is not None or address.query or address.fragment):
            raise MigrationError("Use the Odoo HTTPS address without credentials or query parameters")
    for section, fields in [
        ("source", ("include_archived", "catalog_only", "include_floors", "include_preparation_notes")),
        ("mapping", ("include_off_menu", "accept_menu_order_difference")),
    ]:
        for field in fields:
            if type(config[section][field]) is not bool:
                raise MigrationError(f"{section}.{field}: expected true or false")
    for name, values in config["mapping"].items():
        if name not in {"include_off_menu", "accept_menu_order_difference"} and not isinstance(values, dict):
            raise MigrationError(f"mapping.{name}: expected an object")


def open_run(root, args):
    config_path = root / "migration.json"
    config = read_json(config_path)
    creating = config is None
    name = getattr(args, "name", None)
    namespace = getattr(args, "namespace", None)
    source = getattr(args, "source", None)
    profile = getattr(args, "source_profile", None)
    source_name = getattr(args, "source_system", None)
    target = getattr(args, "target", None)
    modules = getattr(args, "modules", None)
    if creating:
        if args.command != "run":
            raise MigrationError("Run the migration once before recording progress")
        if any((root / name).exists() for name in ("migration-progress.html", "progress.json", "output")):
            raise MigrationError("Use a new run directory to preserve existing migration files")
        slug = re.sub(r"[^a-z0-9]+", "_", (name or root.name).lower()).strip("_")
        source_path = source.resolve() if source else None
        if profile is None:
            profile = (NORMALIZED if source_name is not None
                       else infer_source_profile(source_path or root / "source"))
        prefix = "ls" if profile == LIGHTSPEED else "pos"
        namespace = namespace or f"{prefix}_{slug[:40] or 'restaurant'}"
        config = defaults(name or root.name, namespace, source_path, target)
        config["source"]["profile"] = profile
        if source_name is not None:
            config["source"]["system"] = source_name.strip()
        check_config(config)
    else:
        check_config(config)
        for supplied, current, label in (
            (namespace, config["namespace"], "namespace"), (name, config["name"], "name"),
            (target, config["target"]["url"], "target"),
            (profile, source_profile(config["source"]), "source profile"),
            (source_name.strip() if source_name is not None else None, source_system(config["source"]), "source system"),
        ):
            if supplied is not None and supplied != current:
                raise MigrationError(f"The saved {label} differs. Review migration.json or use a new run directory.")
        if source and source.resolve() != (root / config["source"]["path"]).resolve():
            raise MigrationError("The source path differs. Review migration.json before changing the export used for this run.")
    if creating or modules is not None:
        if modules is not None:
            config.setdefault("documentation", {})["extra_modules"] = modules
        reference_index(config)
        write_json(config_path, config)
    (root / "source").mkdir(exist_ok=True)
    return config


def snapshot_id(config, files):
    fingerprints = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items() if path}
    material = json.dumps([config, fingerprints], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(material.encode()).hexdigest()[:16], fingerprints


def point(status, text, link=None):
    entry = {"status": status, "text": text}
    if link:
        entry["link"] = link
    return entry


def task(identity, section, title, status, *steps):
    return {"id": identity, "section": section, "title": title, "status": status, "steps": list(steps)}


def readback_base(target):
    # A previously verified export belongs to the company and database it was captured from.
    fields = [target[field] for field in ("url", "company_id", "version")]
    scope = hashlib.sha256(json.dumps(fields).encode()).hexdigest()[:16]
    return Path("readbacks") / scope


def readback(root, path, step, timing):
    path = root / path
    if not path.is_file():
        return None, None
    try:
        return read_target(path, step, before=timing == "before"), None
    except (MigrationError, OSError, UnicodeError, csv.Error) as error:
        return None, str(error)


def inventory_conflicts(step, actual):
    findings = collisions(step, actual)
    by_id = {record["id"]: record for record in actual}
    identity = step.collisions[0]
    for expected in step.rows:
        record = by_id.get(expected["id"])
        if record and any(comparable(record[field], field) != comparable(expected[field], field) for field in identity):
            findings.append({"id": expected["id"], "reason": "External ID belongs to a different identity",
                             "fields": list(identity)})
    return findings


def compile_step(root, output, readbacks, target, namespace, step, prior):
    before_path = readbacks / "before" / f"{step.key}.csv"
    after_path = readbacks / "after" / f"{step.key}.csv"
    before, before_error = readback(root, before_path, step, "before")
    after, after_error = readback(root, after_path, step, "after")
    restrictions = list(step.restrictions)
    if not supports_odoo(target["version"]):
        restrictions.append("Confirm Odoo 20 before using this native import schema.")
    if not target["url"]:
        restrictions.append("Record the intended Odoo URL.")
    if not target["company_id"] and "Confirm the Odoo company External ID." not in restrictions:
        restrictions.append("Confirm the Odoo company External ID.")

    report = {"model": step.model, "expected": len(step.rows)}
    before_conflicts = []
    if before is not None:
        try:
            before_conflicts = inventory_conflicts(step, before)
        except MigrationError as error:
            before_error = f"{before_path.name}: {error}"
    report["before_conflicts"] = before_conflicts
    reasons = list(restrictions)
    if before_error:
        reasons.append(before_error)
    elif before is None:
        reasons.append(f"Capture {before_path.as_posix()} across the relevant target records.")
    if before_conflicts:
        reasons.append(f"Resolve {len(before_conflicts)} target identity conflicts before loading.")
    blocked_dependencies = [dep for dep in step.depends_on if prior[dep] not in {"ready", "verified"}]
    if blocked_dependencies:
        reasons.append("Resolve earlier import stages: " + ", ".join(blocked_dependencies) + ".")
    good = False
    if after is not None and not restrictions:
        try:
            report.update(verify(step, after, namespace))
            good = (report["matched"] == report["expected"] and not report["duplicate_matches"]
                    and not report["extra_migrated_records"])
        except MigrationError as error:
            after_error = str(error)
    if after_error:
        report["readback_error"] = after_error
    status = "verified" if good else "waiting" if reasons else "in_progress" if after is not None or after_error else "ready"
    folder = "imports" if not reasons or good else "drafts"
    file = output / folder / step.filename
    write_csv(root / file, step.columns, step.rows)
    superseded = "drafts" if folder == "imports" else "imports"
    (root / output / superseded / step.filename).unlink(missing_ok=True)
    plan = {
        "key": step.key, "model": step.model, "status": status, "rows": len(step.rows),
        "file": file.as_posix(), "depends_on": list(step.depends_on), "blocked_by": [] if good else reasons,
        "before": before_path.as_posix(), "after": after_path.as_posix(),
    }
    evidence = [
        point("verified" if good else "ready" if not reasons else "waiting",
              f"{len(step.rows)} planned records for {step.model}.", file.as_posix()),
    ]
    if not good:
        evidence.extend(point("waiting", reason) for reason in reasons)
    if good:
        evidence.append(point("verified", f"Matched all {report['matched']} target records by External ID and every exported field.",
                              plan["after"]))
    elif after_error:
        evidence.append(point("in_progress", f"Readback needs attention. {after_error}", "output/verification.json"))
    elif "matched" in report:
        evidence.append(point("in_progress", f"Matched {report['matched']} of {report['expected']}. Review the field differences and any extra migration IDs.",
                              "output/verification.json"))
    elif not reasons:
        evidence.append(point("pending", "Run Odoo’s import Test, apply the scoped import, then capture an independent readback."))
    return plan, report, task(f"import-{step.key}", "imports", step.title, status, *evidence)


def live_cards(progress, revision, counts):
    cards = []
    definitions = dict(LIVE_TASKS)
    for identity, record in progress.items():
        definitions[identity] = (record["title"], record["section"], record["summary"])
    for identity, (title, section, detail) in definitions.items():
        entry = progress.get(identity)
        if entry and entry["revision"] == revision:
            steps = [point(entry["status"], entry["summary"], entry.get("evidence"))]
            for check in entry.get("checks", []):
                steps.append(point(check["status"], check["summary"], check.get("evidence")))
            open_checks = {step["status"] for step in steps} - {"verified", "excluded"}
            status = entry["status"]
            if status == "verified" and open_checks:
                status = next((value for value in ("waiting", "discussion") if value in open_checks), "in_progress")
            cards.append(task(identity, section, title, status, *steps))
        elif entry:
            cards.append(task(identity, section, title, "waiting",
                              point("waiting", "The source or target mapping changed since the last evidence. Recheck the applicable setup."),
                              point("pending", entry["summary"], entry.get("evidence"))))
        else:
            cards.append(task(identity, section, title, "pending", point("pending", detail)))
    if counts.get("manual_review"):
        message = "Manual-price items held out of the saleable menu: " + ", ".join(counts["manual_review"])
        card = next(item for item in cards if item["id"] == "modifiers")
        if card["status"] != "excluded":
            card["steps"].append(point("discussion", message))
            if card["status"] in {"pending", "verified"}:
                card["status"] = "discussion"
    return cards


def build(root, config, progress, revision, files, fingerprints):
    output = Path("output") / revision
    readbacks = readback_base(config["target"])
    for timing in ("before", "after"):
        (root / readbacks / timing).mkdir(parents=True, exist_ok=True)
    cards = []
    errors = []
    planned = []
    counts = {}
    modules, references = reference_index(config)
    docs_path = Path("output/documentation-index.md")
    write_text(root / docs_path, references)
    docs_ready = supports_odoo(config["target"]["version"])
    docs_status = "verified" if docs_ready else "waiting"
    docs_message = (f"Official references prepared for {len(modules)} topics. Review the ones that apply."
                    if docs_ready else "Confirm the Odoo version and match the official documentation to the target.")
    cards.append(task("source-documentation", "planning", "Versioned reference index", docs_status,
                      point(docs_status, docs_message, docs_path.as_posix())))
    try:
        catalog_only = config["source"]["catalog_only"]
        placements = read_menu(files["menu"], config["source"]["menu"]) if files["menu"] and not catalog_only else []
        items = read_items(files, placements, config["source"]["include_archived"])
        catalog, normalized, menu, counts = catalog_plan(config, items, placements)
        planned.extend(catalog)
        write_csv(root / output / "normalized-products.csv", normalized[0], normalized)
        if menu:
            write_csv(root / output / "menu-crosswalk.csv", menu[0], menu)
        cards.append(task("source-catalog", "export", "Catalog and menu snapshot", "verified",
                          point("verified", f"{counts['active']} active and {counts['archived']} archived records passed source validation.",
                                (output / "normalized-products.csv").as_posix()),
                          point("verified" if menu else "excluded" if catalog_only else "pending",
                                "Menu excluded from the catalog-only run." if catalog_only else
                                f"{counts['screens']} screens and {counts['placements']} placements captured. "
                                f"{counts['pos']} products are planned as saleable in Odoo.",
                                (output / "menu-crosswalk.csv").as_posix() if menu else None)))
    except (MigrationError, OSError, UnicodeError, csv.Error) as error:
        errors.append(str(error))
        cards.append(task("source-catalog", "export", "Catalog and menu snapshot", "waiting", point("waiting", str(error))))

    try:
        included = config["source"]["include_floors"]
        tables = read_tables(files["tables"]) if included else []
        layout, crosswalk, numbers = floor_plan(config, tables, read_json(root / "table-numbers.json", {}))
        planned.extend(layout)
        if crosswalk:
            write_csv(root / output / "table-crosswalk.csv", crosswalk[0], crosswalk)
            write_json(root / "table-numbers.json", numbers)
        status = "verified" if tables else "pending" if included else "excluded"
        cards.append(task("source-floors", "export", "Floor and table snapshot", status,
                          point(status,
                                f"{len(tables)} tables across {len({t['floor'] for t in tables})} floors, "
                                f"with {sum(int(t['seats']) for t in tables)} seats." if tables
                                else "Capture the source floor list, labels, seat counts and geometry." if included
                                else "Floor and table export excluded from this run.",
                                (output / "table-crosswalk.csv").as_posix() if crosswalk else None)))
    except (MigrationError, OSError, UnicodeError, csv.Error) as error:
        errors.append(str(error))
        cards.append(task("source-floors", "export", "Floor and table snapshot", "waiting", point("waiting", str(error))))

    try:
        included = config["source"]["include_preparation_notes"]
        notes = read_notes(files["notes"]) if included else []
        if notes:
            fields = list(dict.fromkeys(key for row in notes for key in row))
            write_csv(root / output / "preparation-notes.csv", fields, notes)
            cards.append(task("source-prep", "export", "Preparation instructions", "verified",
                              point("verified", f"Captured {len(notes)} choices in {len({row['instruction'] for row in notes})} groups.",
                                    (output / "preparation-notes.csv").as_posix())))
        else:
            status = "pending" if included else "excluded"
            message = "Capture the source kitchen and bar notes." if included else "Preparation note export excluded from this run."
            cards.append(task("source-prep", "export", "Preparation instructions", status, point(status, message)))
    except (MigrationError, OSError, UnicodeError, csv.Error) as error:
        errors.append(str(error))
        cards.append(task("source-prep", "export", "Preparation instructions", "waiting", point("waiting", str(error))))

    plan = []
    reports = {}
    prior = {}
    for step in planned:
        record, report, card = compile_step(root, output, readbacks, config["target"], config["namespace"], step, prior)
        prior[step.key] = record["status"]
        plan.append(record)
        reports[step.key] = report
        cards.append(card)
    cards.extend(live_cards(progress, revision, counts))
    written = datetime.now(timezone.utc).isoformat(timespec="seconds")
    origin = {"profile": source_profile(config["source"]), "system": source_system(config["source"])}
    write_json(root / "output" / "import-plan.json", {
        "revision": revision, "updated_at": written, "target": config["target"]["url"],
        "source": origin, "source_fingerprints": fingerprints, "source_errors": errors, "stages": plan,
    })
    write_json(root / "output" / "verification.json", {
        "revision": revision, "updated_at": written, "source": origin, "source_counts": counts, "stages": reports,
    })
    links = [("Vendor documentation", docs_path), ("Import plan", Path("output/import-plan.json")),
             ("Verification report", Path("output/verification.json")), ("Table crosswalk", output / "table-crosswalk.csv")]
    data = {
        "name": config["name"], "revision": revision, "updated_at": written, "statuses": STATUSES,
        "sections": SECTIONS, "items": cards, "counts": counts, "source": origin,
        "links": [{"text": title, "link": path.as_posix()} for title, path in links if (root / path).is_file()],
    }
    # JSON is inert in the page. Escaping '<' keeps arbitrary source text from ending the script tag.
    embedded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    template = ASSET.read_text(encoding="utf-8")
    write_text(root / "migration-progress.html", template.replace("__MIGRATION_DATA__", embedded, 1))
    return plan, errors


def checked_evidence(root, value):
    if not value:
        return ""
    relative = Path(value)
    actual = (root / relative).resolve()
    if relative.is_absolute() or not actual.is_relative_to(root) or not actual.is_file():
        raise MigrationError("Evidence must be an existing file inside the run directory")
    return actual.relative_to(root).as_posix()


def record_progress(root, args, progress, revision):
    if not re.fullmatch(r"[a-z][a-z0-9-]*", args.task):
        raise MigrationError("Use a lowercase task ID with hyphens")
    if args.task.startswith(("import-", "source-")):
        raise MigrationError("Record live work with its own task ID. Source and readback statuses are computed.")
    existing = progress.get(args.task)
    if not existing and args.task not in LIVE_TASKS and not args.title:
        raise MigrationError("Give a new task a title")
    fallback = LIVE_TASKS.get(args.task)
    title = args.title or (existing["title"] if existing else fallback[0])
    section = args.section or (existing["section"] if existing else fallback[1] if fallback else "configuration")
    evidence = checked_evidence(root, args.evidence)
    if args.status == "verified" and not evidence:
        raise MigrationError("Attach local readback or operating evidence for a verified task")
    check = {"status": args.status, "summary": args.summary, "evidence": evidence}
    if args.check:
        if not existing or existing["revision"] != revision:
            raise MigrationError("Record the current task status before adding a substep")
        checks = [entry for entry in existing.get("checks", []) if entry["id"] != args.check]
        existing["checks"] = [*checks, {"id": args.check, **check}]
    else:
        old_checks = existing.get("checks", []) if existing and existing["revision"] == revision else []
        progress[args.task] = {
            "title": title, "section": section, "revision": revision, **check, "checks": old_checks,
        }
    write_json(root / "progress.json", progress)


def execute(root, args):
    config = open_run(root, args)
    source = config["source"]
    files = source_files(root / source["path"], source_profile(source))
    revision, fingerprints = snapshot_id(config, files)
    progress = read_json(root / "progress.json", {})
    if args.command == "record":
        record_progress(root, args, progress, revision)
    stages, errors = build(root, config, progress, revision, files, fingerprints)
    print(f"Dashboard: {root / 'migration-progress.html'}")
    print(f"Import plan: {root / 'output' / 'import-plan.json'}")
    for stage in stages:
        print(f"  {stage['model']}: {stage['status']} ({stage['rows']} records)")
    for error in errors:
        print(f"Waiting: {error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    run = subcommands.add_parser("run", help="Build or refresh the dashboard, plan and readback report")
    record = subcommands.add_parser("record", help="Record progress for a live configuration task")
    for command in (run, record):
        command.add_argument("--run-dir", type=Path, required=True)
    run.add_argument("--name")
    run.add_argument("--namespace")
    run.add_argument("--source", type=Path)
    run.add_argument("--source-profile", choices=SOURCE_PROFILES,
                     help="Export layout; defaults to normalized CSV or a recognized K-Series layout")
    run.add_argument("--source-system", help="Name of the source POS; selects normalized input unless a profile is supplied")
    run.add_argument("--target")
    run.add_argument("--modules", type=lambda value: [name.strip() for name in value.split(",") if name.strip()],
                     help="Comma-separated additional vendor documentation topics")
    record.add_argument("--task", required=True)
    record.add_argument("--status", required=True, choices=STATUSES)
    record.add_argument("--summary", required=True)
    record.add_argument("--title")
    record.add_argument("--section", choices=("planning", "configuration", "equipment"))
    record.add_argument("--evidence")
    record.add_argument("--check", help="Record or replace this substep without changing the parent status")
    args = parser.parse_args()
    try:
        root = args.run_dir.resolve()
        root.mkdir(parents=True, exist_ok=True)
        with (root / ".migration.lock").open("a", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            execute(root, args)
    except (ValueError, OSError, UnicodeError, csv.Error, KeyError, TypeError) as error:
        parser.exit(2, f"Migration workspace: {error}\n")


if __name__ == "__main__":
    main()
