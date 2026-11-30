"""Select a versioned vendor reading list for a migration run."""

import json
import re
from pathlib import Path

from source import MigrationError


DEFAULT_MODULES = ("catalog", "restaurant", "floors", "taxes")
REGISTRY = Path(__file__).resolve().parents[1] / "assets" / "vendor-docs.json"


def supports_odoo(version):
    return bool(re.match(r"^(?:saas~)?20(?:[.+-]|$)", str(version)))


def reference_index(config):
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    documentation = config.get("documentation", {})
    if not isinstance(documentation, dict):
        raise MigrationError("documentation must be an object")
    selected = documentation.get("extra_modules", [])
    if not isinstance(selected, list) or not all(isinstance(module, str) for module in selected):
        raise MigrationError("documentation.extra_modules must be a list of module names")
    unknown = set(selected) - registry.keys()
    if unknown:
        options = ", ".join(sorted(registry))
        raise MigrationError(f"Unknown documentation modules: {', '.join(sorted(unknown))}. Available: {options}")
    modules = list(dict.fromkeys([*DEFAULT_MODULES, *selected]))
    version = config["target"]["version"]
    has_profile = not version or supports_odoo(version)
    lines = ["# Vendor documentation for this migration", ""]
    if not version:
        lines.append("Target version is unconfirmed. The candidate Odoo reading list is for 20.0.")
    elif has_profile:
        lines.append(f"Target {version}. The bundled reading list uses the Odoo 20.0 documentation and model sources.")
    else:
        lines.append(f"Target {version}. Match the target's official Odoo documentation before using this migration profile.")
    lines += [
        "",
        "Open the relevant pages and save dated findings in `evidence/vendor-docs.md` before planning live work. "
        "Record the installed or planned modules, any tenant-specific differences, and the import or configuration route you verified.",
        "",
    ]
    for module in modules:
        entry = registry[module]
        lines += [f"## {entry['title']}", "", entry["questions"], ""]
        for vendor, label, url in entry["sources"]:
            if has_profile or vendor != "Odoo":
                lines.append(f"- [{vendor} · {label}]({url})")
        lines.append("")
    return modules, "\n".join(lines)
