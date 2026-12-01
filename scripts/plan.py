"""Plan Odoo imports and compare their fields with independent Odoo exports."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal

from source import MigrationError, csv_rows, integer, key, menu_order, money, unique_index


XML_ID = re.compile(r"^[A-Za-z0-9_]+\.[A-Za-z0-9_.-]+$")
PRODUCT_FIELDS = {
    "id": ("External ID",),
    "name": ("Name", "Product Name", "Nom"),
    "default_code": ("Internal Reference", "SKU", "Référence interne"),
    "list_price": ("Sales Price", "Price", "Prix de vente"),
    "standard_price": ("Cost", "Coût"),
    "barcode": ("Barcode", "Code-barres"),
    "active": ("Active", "Actif"),
    "sale_ok": ("Sales", "Can be Sold", "Peut être vendu", "Ventes"),
    "available_in_pos": ("Available in POS", "Point of Sale", "Disponible dans le PdV"),
    "company_id/id": ("Company/External ID", "Société/ID externe"),
    "taxes_id/id": ("Sales Taxes/External ID", "Customer Taxes/External ID", "Taxes de vente/ID externe"),
    "pos_categ_ids/id": ("Point of Sale Category/External ID", "POS Product Categories/External ID",
                         "PoS Product Categories/External ID", "Category/External ID"),
    "pos_sequence": ("POS Sequence", "PoS Sequence"),
}
CATEGORY_FIELDS = {
    "id": ("External ID",), "name": ("Name", "Nom"), "sequence": ("Sequence", "Séquence"),
}
TABLE_FIELDS = {
    "id": ("External ID",), "floor_id/id": ("Floor/External ID", "Floor Plan/External ID"),
    "table_number": ("Table Number",), "seats": ("Seats", "Number of Seats"),
}


@dataclass
class ImportStep:
    key: str
    title: str
    model: str
    filename: str
    columns: dict
    rows: list
    collisions: tuple
    depends_on: tuple = ()
    restrictions: tuple = ()


def external_id(namespace, kind, identity):
    suffix = re.sub(r"[^a-z0-9]+", "_", key(identity))[:32] or "record"
    digest = hashlib.sha256(identity.encode()).hexdigest()[:16]
    return f"__import__.{namespace}_{kind}_{suffix}_{digest}"


def checked_id(value, label):
    if not isinstance(value, str) or not XML_ID.fullmatch(value):
        raise MigrationError(f"{label}: expected an Odoo External ID such as module.record")
    return value


def mapped_id(config, field, identity, kind):
    values = config["mapping"][field]
    if identity in values:
        return checked_id(values[identity], f"mapping.{field}.{identity}")
    return external_id(config["namespace"], kind, identity)


def od_number(amount):
    return format(amount, "f")


def ensure_distinct_ids(rows, label):
    unique_index(rows, "id", label)


def catalog_plan(config, items, placements):
    target = config["target"]
    source = config["source"]
    mapping = config["mapping"]
    offer = {p.item_key for p in placements}
    restrictions = []
    if not placements and not source["catalog_only"]:
        restrictions.append("Capture the selected POS menu or record that this run is catalog-only.")
    if not source["currency"] or target["currency"] != source["currency"]:
        restrictions.append("Confirm matching source and Odoo sales currencies.")
    if type(source["prices_include_tax"]) is not bool or target["prices_include_tax"] is not source["prices_include_tax"]:
        restrictions.append("Confirm matching tax-inclusive or tax-exclusive selling prices.")
    if not target["company_id"]:
        restrictions.append("Confirm the Odoo company External ID.")
    company = target["company_id"]

    manual = mapping["manual_prices"]
    invalid = set(manual) - {identity for identity, item in items.items() if item.mode == "manual"}
    if invalid:
        raise MigrationError(f"Manual-price overrides must reference confirmed manual-price item keys: {', '.join(sorted(invalid))}")
    visible = {
        identity for identity, item in items.items()
        if item.active and item.kind == "article"
        and (item.mode != "manual" or identity in manual)
        and (identity in offer or mapping["include_off_menu"])
        and not source["catalog_only"]
    }
    ordered, cycle, repeated = menu_order(placements, visible)
    if (cycle or repeated) and not mapping["accept_menu_order_difference"]:
        restrictions.append("Review the menu order conflict or repeated tiles before using one Odoo sequence.")
    sequence = {identity: index * 10 for index, identity in enumerate(ordered, start=1)}
    screens = list(dict.fromkeys(p.screen for p in placements))
    routes = list(dict.fromkeys(mapping["routing_by_department"].values()))
    if any(not isinstance(route, str) or not route.strip() for route in routes):
        raise MigrationError("Routing category names must be nonempty text")
    category_names = [(f"menu:{name}", name) for name in screens] + [(f"route:{name}", name) for name in routes]
    if len({key(name) for _, name in category_names}) != len(category_names):
        raise MigrationError("Use distinct names for POS menu categories and preparation routes")
    categories = [
        {"id": mapped_id(config, "category_ids", code, "category"), "name": name, "sequence": str(index * 10)}
        for index, (code, name) in enumerate(category_names, start=1)
    ]
    ensure_distinct_ids(categories, "Categories")
    category_ids = {code: row["id"] for (code, _), row in zip(category_names, categories)}
    memberships = defaultdict(list)
    for p in placements:
        memberships[p.item_key].append(category_ids[f"menu:{p.screen}"])

    unknown_tax = set()
    item_taxes = mapping["taxes_by_sku"]
    unknown_items = set(item_taxes) - items.keys()
    if unknown_items:
        raise MigrationError("Tax overrides reference unknown item keys: " + ", ".join(sorted(unknown_items)))
    products = []
    normalized = []
    for item in items.values():
        identity = item.item_key
        price = money(manual[identity], f"Item {identity} manual price") if identity in manual else item.price
        # An open-price item without a target workflow stays out of the saleable register.
        price = Decimal(0) if price is None else price
        tax_ids = item_taxes.get(identity, mapping["taxes_by_department"].get(item.department))
        if tax_ids is None:
            unknown_tax.add(item.department or "(blank department)")
            tax_ids = []
        if not isinstance(tax_ids, list):
            raise MigrationError(f"Tax setting for item {identity!r} must be a list of External IDs")
        categories_of_item = list(dict.fromkeys(memberships.get(identity, [])))
        route = mapping["routing_by_department"].get(item.department)
        if route and identity in visible:
            categories_of_item.append(category_ids[f"route:{route}"])
        record = {
            "id": mapped_id(config, "product_ids", identity, "product"),
            "name": item.name, "default_code": item.sku, "list_price": od_number(price),
            "standard_price": od_number(item.cost), "barcode": item.barcode,
            "active": str(item.active).lower(), "sale_ok": str(item.active and item.kind == "article").lower(),
            "available_in_pos": str(identity in visible).lower(),
            "company_id/id": company,
            "taxes_id/id": ",".join(checked_id(value, f"Tax for {item.department!r}") for value in tax_ids),
            "pos_categ_ids/id": ",".join(categories_of_item),
            "pos_sequence": str(sequence.get(identity, (len(sequence) + len(products) + 1) * 10)),
        }
        products.append(record)
        normalized.append({
            **record, "source_item_key": identity, "source_department": item.department, "source_kind": item.kind,
            "source_price_mode": item.mode, "source_price": "" if item.price is None else od_number(item.price),
            "source_parent_sku": item.parent_sku, "source_parent_item_key": item.parent_item_key,
            "source_button": item.button,
        })
    ensure_distinct_ids(products, "Products")
    duplicates = [code for code, count in Counter(p["barcode"] for p in products if p["barcode"]).items() if count > 1]
    if duplicates:
        restrictions.append(f"Resolve repeated barcodes in the source catalog ({len(duplicates)} repeated values).")
    if unknown_tax:
        restrictions.append("Map source department sales taxes: " + ", ".join(sorted(unknown_tax)) + ".")

    steps = []
    if categories:
        steps.append(ImportStep("pos-categories", "POS categories", "pos.category", "01-pos-categories.csv",
                                CATEGORY_FIELDS, categories, (("name",),)))
    steps.append(ImportStep("products", "Product templates", "product.template", "02-products.csv",
                            PRODUCT_FIELDS, products, (("default_code",), ("barcode",)),
                            ("pos-categories",) if categories else (), tuple(restrictions)))
    menu = [
        {
            "screen": p.screen, "position": p.position, "sku": items[p.item_key].sku, "source_item_key": p.item_key,
            "source_button": p.button or items[p.item_key].button or items[p.item_key].name,
            "source_color": p.color, "source_style": p.style, "odoo_product": items[p.item_key].name,
            "odoo_category_id": category_ids[f"menu:{p.screen}"],
            "available_in_pos": str(p.item_key in visible).lower(),
        }
        for p in placements
    ]
    counts = {
        "active": sum(it.active for it in items.values()), "archived": sum(not it.active for it in items.values()),
        "screens": len(screens), "placements": len(placements), "menu_skus": len(offer),
        "pos": len(visible), "pos_placements": sum(p.item_key in visible for p in placements),
        "manual_review": [item.item_key for item in items.values()
                          if item.active and item.mode == "manual" and item.item_key not in manual],
        "modifiers": sum(it.active and it.kind == "subitem" for it in items.values()),
        "combos": sum(it.active and it.kind == "combo" for it in items.values()),
        "menu_order_conflict": cycle or repeated,
    }
    return steps, normalized, menu, counts


def floor_plan(config, tables, previous):
    if not tables:
        return [], [], previous
    floors = list(dict.fromkeys(row["floor"] for row in tables))
    floor_rows = [
        {"id": mapped_id(config, "floor_ids", name, "floor"), "name": name, "sequence": str(position * 10)}
        for position, name in enumerate(floors, start=1)
    ]
    floor_ids = {row["name"]: row["id"] for row in floor_rows}
    ensure_distinct_ids(floor_rows, "Floors")
    for table in tables:
        identity = json.dumps([table["floor"], table.get("source_table_reference") or table["table_name"]],
                              ensure_ascii=False, separators=(",", ":"))
        table["id"] = mapped_id(config, "table_ids", identity, "table")
    ensure_distinct_ids(tables, "Tables")

    # Reserve earlier numbers before assigning new labels. Keep removed IDs reserved
    # so reintroducing an old table restores its known number.
    numbers = {record_id: integer(number, "Saved table number") for record_id, number in previous.items()}
    for record_id, number in config["mapping"]["table_numbers"].items():
        numbers[record_id] = integer(number, f"Table number override for {record_id}")
    used = set(numbers.values())
    if len(used) != len(numbers):
        raise MigrationError("Table number overrides conflict with existing assignments")
    for table in tables:
        label = table["table_name"]
        if table["id"] not in numbers and label.isascii() and label.isdecimal() and int(label) not in used:
            numbers[table["id"]] = int(label)
            used.add(int(label))
    candidate = 101
    rows = []
    layout = []
    for table in tables:
        record_id = table["id"]
        if record_id not in numbers:
            while candidate in used:
                candidate += 1
            numbers[record_id] = candidate
            used.add(candidate)
        number = str(numbers[record_id])
        rows.append({"id": record_id, "floor_id/id": floor_ids[table["floor"]],
                     "table_number": number, "seats": table["seats"]})
        layout.append({**table, "odoo_floor_id": floor_ids[table["floor"]], "odoo_table_number": number})
    return [
        ImportStep("floors", "Restaurant floors", "restaurant.floor", "03-floors.csv", CATEGORY_FIELDS,
                   floor_rows, (("name",),)),
        ImportStep("tables", "Restaurant tables", "restaurant.table", "04-tables.csv", TABLE_FIELDS,
                   rows, (("floor_id/id", "table_number"),), ("floors",)),
    ], layout, numbers


def comparable(value, field):
    if field in {"active", "sale_ok", "available_in_pos"}:
        normalized = key(value)
        if normalized in {"1", "true", "yes", "oui", "vrai"}:
            return True
        if normalized in {"", "0", "false", "no", "non", "faux"}:
            return False
        raise MigrationError(f"{field}: unrecognized Boolean {value!r}")
    if field in {"list_price", "standard_price"}:
        return money(value, field)
    if field in {"pos_sequence", "sequence", "table_number", "seats"}:
        return integer(value, field)
    if field in {"taxes_id/id", "pos_categ_ids/id"}:
        return frozenset(part.strip() for part in value.split(",") if part.strip())
    return value


def collisions(step, actual):
    findings = []
    for fields in step.collisions:
        index = defaultdict(set)
        for row in actual:
            if all(row[field] != "" for field in fields):
                values = tuple(comparable(row[field], field) for field in fields)
                index[values].add(row["id"])
        for row in step.rows:
            values = tuple(comparable(row[field], field) for field in fields)
            other = index[values] - {row["id"]}
            if other:
                findings.append({
                    "id": row["id"], "fields": list(fields), "value": [str(v) for v in values],
                    "conflicting_external_ids": sorted(other),
                })
    return findings


def read_target(path, step, before=False):
    if before:
        columns = {"id", *(field for group in step.collisions for field in group)}
    else:
        columns = tuple(step.columns)
    records = list(csv_rows(path, step.columns, columns))
    unique_index(records, "id", path.name)
    return records


def verify(step, actual, namespace):
    found = unique_index(actual, "id", step.title)
    expected = {row["id"] for row in step.rows}
    matching = 0
    differences = []
    for row in step.rows:
        counterpart = found.get(row["id"])
        if counterpart is None:
            differences.append({"id": row["id"], "reason": "Missing target record"})
            continue
        changes = [
            {"field": field, "expected": value, "actual": counterpart[field]}
            for field, value in row.items() if comparable(value, field) != comparable(counterpart[field], field)
        ]
        if changes:
            differences.append({"id": row["id"], "fields": changes})
        else:
            matching += 1
    extra = sorted(record_id for record_id in found if record_id.startswith(f"__import__.{namespace}_")
                   and record_id not in expected)
    return {"expected": len(step.rows), "matched": matching, "differences": differences,
            "duplicate_matches": collisions(step, actual), "extra_migrated_records": extra}
