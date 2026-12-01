"""Select a versioned vendor reading list for a migration run."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from source import LIGHTSPEED, MigrationError, source_profile, source_system


DEFAULT_MODULES = ("catalog", "restaurant", "floors", "taxes")
REGISTRY = Path(__file__).resolve().parents[1] / "assets" / "vendor-docs.json"


def supports_odoo(version):
    return bool(re.match(r"^(?:saas~)?20(?:[.+-]|$)", str(version)))


def source_links(documentation):
    entries = documentation.get("source_references", [])
    if not isinstance(entries, list):
        raise MigrationError("documentation.source_references must be a list of title and URL objects")
    lines = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("title"), str) or not isinstance(entry.get("url"), str):
            raise MigrationError("Each source reference needs a text title and HTTPS URL")
        title, url = entry["title"], entry["url"]
        address = urlsplit(url)
        if (not title.strip() or len(title.splitlines()) != 1 or any(char.isspace() for char in url)
                or any(char in url for char in '<>') or address.scheme != "https" or not address.hostname
                or address.username is not None or address.password is not None):
            raise MigrationError("Use a one-line title and an official HTTPS source URL without credentials")
        safe_title = re.sub(r"([\\\[\]<>])", r"\\\1", title.strip())
        lines.append(f"- [{safe_title}](<{url}>)")
    return lines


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
    source = config["source"]
    profile = source_profile(source)
    version = config["target"]["version"]
    has_profile = not version or supports_odoo(version)
    lines = ["# Vendor documentation for this migration", "", f"Source system · {source_system(source)}", ""]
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
    links = source_links(documentation)
    if profile != LIGHTSPEED or links:
        lines += ["## Source-system documentation", "",
                  "Check the source vendor's official export, API and configuration guides for this edition and location. "
                  "Record the supported route and the coverage gaps before normalizing the inputs.", "", *links, ""]
    for module in modules:
        entry = registry[module]
        lines += [f"## {entry['title']}", "", entry["questions"], ""]
        for vendor, label, url in entry["sources"]:
            if (vendor != "Odoo" or has_profile) and (vendor != "Lightspeed" or profile == LIGHTSPEED):
                lines.append(f"- [{vendor} · {label}]({url})")
        lines.append("")
    return modules, "\n".join(lines)
