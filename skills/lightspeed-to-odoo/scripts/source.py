"""Read the Lightspeed exports without changing the source files."""

import csv
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from heapq import heapify, heappop, heappush


class MigrationError(ValueError):
    """An input needs to be corrected before it can be used."""


def key(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in text if char.isalnum() and not unicodedata.combining(char))


def csv_rows(path, columns, required):
    """Accept technical field names and the listed, unambiguous display aliases."""
    aliases = {key(label): name for name, labels in columns.items() for label in (name, *labels)}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        first = handle.readline()
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(first, delimiters=",;\t")
        except csv.Error:
            dialect = "excel"
        reader = csv.reader(handle, dialect, strict=True)
        headers = next(reader, [])
        mapped = [aliases.get(key(header)) for header in headers]
        fields = [name for name in mapped if name]
        if len(fields) != len(set(fields)):
            raise MigrationError(f"{path.name}: more than one column maps to the same field")
        missing = sorted(set(required) - set(fields))
        if missing:
            raise MigrationError(f"{path.name}: missing columns {', '.join(missing)}")
        for line, row in enumerate(reader, start=2):
            if not any(value.strip() for value in row):
                continue
            if len(row) != len(headers):
                raise MigrationError(f"{path.name}: wrong column count on record {line}")
            yield {name: value.strip() for name, value in zip(mapped, row) if name}


def money(value, context):
    value = str(value).replace("\u00a0", "").replace("\u202f", "").replace(",", ".").strip()
    try:
        amount = Decimal(value)
    except InvalidOperation as error:
        raise MigrationError(f"{context}: invalid amount {value!r}") from error
    if not amount.is_finite():
        raise MigrationError(f"{context}: non-finite amount")
    return amount


def integer(value, context, minimum=0):
    if not re.fullmatch(r"[0-9]+", str(value)) or int(value) < minimum:
        raise MigrationError(f"{context}: expected a whole number of at least {minimum}")
    return int(value)


def unique_index(rows, field, context):
    result = {}
    for row in rows:
        value = row.get(field, "")
        if not value or value in result:
            raise MigrationError(f"{context}: missing or duplicate {field} {value!r}")
        result[value] = row
    return result


def source_files(directory):
    alternatives = {
        "active": ("active-items.csv", "01 Catalog/active-items-native.csv"),
        "archive": ("archived-items.csv", "01 Catalog/archived-items.csv"),
        "settings": ("item-settings.csv", "01 Catalog/active-item-settings.csv"),
        "menu": ("menu.csv", "02 POS Menu/carte-buttons.csv", "02 POS Menu/carte-native.csv"),
        "tables": ("tables.csv", "03 Floor Plans/tables.csv"),
        "notes": ("production-instructions.csv", "04 POS Configuration/production-instructions.csv"),
    }
    return {
        name: next((directory / p for p in paths if (directory / p).is_file()), None)
        for name, paths in alternatives.items()
    }


ITEM_COLUMNS = {
    "sku": ("Internal Reference",),
    "name": ("Nom", "Item Name", "Product Name"),
    "type": ("Item Type", "item_type"),
    "price": ("Prix par défaut", "Default Price", "default_price_eur", "default_price"),
    "cost": ("Prix de revient", "Cost Price", "cost_eur"),
    "department": ("Département", "Accounting Group", "Accounting Group Name"),
    "barcode": ("Code-barres",),
    "price_mode": ("Price Mode", "Pricing Mode", "Mode de prix", "Type de prix", "Price Type"),
    "parent_sku": ("SKU parent",),
    "button": ("Nom du bouton", "pos_button_name", "Button Name"),
}
MENU_COLUMNS = {
    "menu": ("Menu Name",),
    "screen": ("Ecran", "Screens", "Screen Name", "Main Screen"),
    "position": ("screen_position", "Order", "Sequence"),
    "sku": (),
    "button": ("product_button_name", "Button Name", "Nom du bouton"),
    "color": ("button_color", "Button Color", "Couleur du bouton"),
    "style": ("button_style", "Button Style", "Style du bouton"),
    "price_mode": ITEM_COLUMNS["price_mode"],
}
ITEM_TYPES = {
    "article": "article", "item": "article", "regularitem": "article", "standarditem": "article",
    "regular": "article", "standard": "article", "product": "article", "articleindividuel": "article",
    "sousarticle": "subitem", "subitem": "subitem", "modifier": "subitem",
    "combo": "combo", "combination": "combo", "mealcombo": "combo", "menucompose": "combo",
}
PRICE_TYPES = {
    "fixed": "fixed", "fixedprice": "fixed", "prixfixe": "fixed",
    "manual": "manual", "manualprice": "manual", "manuallyenteredprice": "manual",
    "pricedmanually": "manual", "prixsaisimanuellement": "manual", "openprice": "manual",
    "noprice": "none", "aucunprix": "none",
}


def price_mode(value):
    return PRICE_TYPES.get(key(value), "unknown") if value else ""


@dataclass(frozen=True)
class Item:
    sku: str
    name: str
    department: str
    kind: str
    active: bool
    mode: str
    price: Decimal | None
    cost: Decimal
    barcode: str
    parent_sku: str
    button: str


@dataclass(frozen=True)
class Placement:
    screen: str
    position: int
    sku: str
    button: str
    color: str
    style: str
    mode: str


def read_menu(path, selected):
    rows = list(csv_rows(path, MENU_COLUMNS, ("screen", "sku")))
    if not rows:
        raise MigrationError(f"{path.name}: menu has no placement rows")
    menus = {row.get("menu", "") for row in rows}
    if len(menus) > 1 and (not selected or selected not in menus):
        raise MigrationError(f"{path.name}: choose the menu in source.menu from {sorted(menus)}")
    if selected and menus != {""} and selected not in menus:
        raise MigrationError(f"{path.name}: no menu named {selected!r}")
    positions = defaultdict(int)
    used = set()
    screens = {}
    placements = []
    for row in rows:
        if selected and menus != {""} and row.get("menu", "") != selected:
            continue
        screen, sku = row["screen"], row["sku"]
        if not screen or not sku:
            raise MigrationError(f"{path.name}: a menu placement has no screen or SKU")
        screens.setdefault(screen, len(screens))
        positions[screen] += 1
        position = integer(row["position"], f"{screen} position", 1) if row.get("position") else positions[screen]
        if (screen, position) in used:
            raise MigrationError(f"{path.name}: duplicate position {position} in {screen!r}")
        used.add((screen, position))
        placements.append(Placement(screen, position, sku, row.get("button", ""), row.get("color", ""),
                                    row.get("style", ""), price_mode(row.get("price_mode", ""))))
    return sorted(placements, key=lambda item: (screens[item.screen], item.position))


def read_item_settings(path):
    if not path:
        return {}
    modes = {}
    for row in csv_rows(path, {"sku": (), "setting": (), "value": ()}, ("sku", "setting", "value")):
        if key(row["setting"]) in {"pricemode", "pricetype", "modedeprix", "typedeprix"}:
            sku = row["sku"]
            value = price_mode(row["value"])
            if not sku or (sku in modes and modes[sku] != value):
                raise MigrationError(f"{path.name}: missing SKU or conflicting price modes for {sku!r}")
            modes[sku] = value
    return modes


def read_items(files, placements, include_archive):
    if not files["active"]:
        raise MigrationError("The active item export is missing")
    if include_archive and not files["archive"]:
        raise MigrationError("The archived item export is missing. Capture it separately or record an agreed scope exclusion.")
    modes = read_item_settings(files["settings"])
    for placement in placements:
        if placement.mode:
            if placement.sku in modes and modes[placement.sku] != placement.mode:
                raise MigrationError(f"Conflicting price modes for SKU {placement.sku!r}")
            modes[placement.sku] = placement.mode
    result = {}
    for kind in ("active", "archive"):
        if kind == "archive" and not include_archive:
            continue
        file = files[kind]
        active = kind == "active"
        required = ("sku", "name", "department", "price", "cost", "type") if active else (
            "sku", "name", "department", "price", "cost"
        )
        for row in csv_rows(file, ITEM_COLUMNS, required):
            sku = row["sku"]
            if not sku or sku in result:
                raise MigrationError(f"{file.name}: missing or duplicate SKU {sku!r} across the catalog. Check archive coverage.")
            if not row["name"]:
                raise MigrationError(f"{file.name}: SKU {sku!r} has no name")
            item_type = ITEM_TYPES.get(key(row.get("type", "")), "")
            if not item_type and active:
                raise MigrationError(f"{file.name}: unknown active item type {row.get('type')!r} for SKU {sku!r}")
            exported_mode = price_mode(row.get("price_mode", ""))
            enriched_mode = modes.get(sku, "") if active else ""
            if exported_mode and enriched_mode and exported_mode != enriched_mode:
                raise MigrationError(f"Conflicting price modes for SKU {sku!r}")
            mode = exported_mode or enriched_mode or ("fixed" if row["price"] else "unknown")
            if mode == "unknown":
                raise MigrationError(f"{file.name}: confirm the price mode for SKU {sku!r}")
            price = money(row["price"], f"SKU {sku} price") if row["price"] else (
                Decimal(0) if mode == "none" else None
            )
            if price is None and mode == "fixed":
                raise MigrationError(f"{file.name}: fixed-price SKU {sku!r} has no price")
            if mode == "none" and price:
                raise MigrationError(f"{file.name}: no-price SKU {sku!r} also has a nonzero price")
            cost = money(row["cost"], f"SKU {sku} cost") if row["cost"] else Decimal(0)
            result[sku] = Item(sku, row["name"], row["department"], item_type or "archived", active,
                               mode, price, cost, row.get("barcode", ""), row.get("parent_sku", ""),
                               row.get("button", ""))
    if not any(item.active for item in result.values()):
        raise MigrationError("There are no active items in the catalog")
    missing = sorted({p.sku for p in placements if p.sku not in result or not result[p.sku].active})
    if missing:
        raise MigrationError(f"The menu references missing or archived SKUs: {', '.join(missing)}")
    return result


def menu_order(placements, saleable):
    """Solve the shared Odoo sequence against each source screen's order."""
    first = {sku: pos for pos, sku in enumerate(dict.fromkeys(
        p.sku for p in placements if p.sku in saleable
    ))}
    screens = defaultdict(list)
    for placement in placements:
        if placement.sku in first:
            screens[placement.screen].append(placement.sku)
    after = defaultdict(set)
    indegree = dict.fromkeys(first, 0)
    repeated = False
    for screen in screens.values():
        distinct = list(dict.fromkeys(screen))
        repeated |= len(distinct) != len(screen)
        for left, right in zip(distinct, distinct[1:]):
            if right not in after[left]:
                after[left].add(right)
                indegree[right] += 1
    next_skus = [(first[sku], sku) for sku, count in indegree.items() if not count]
    heapify(next_skus)
    order = []
    while next_skus:
        _, sku = heappop(next_skus)
        order.append(sku)
        for next_sku in after[sku]:
            indegree[next_sku] -= 1
            if not indegree[next_sku]:
                heappush(next_skus, (first[next_sku], next_sku))
    cycle = len(order) < len(first)
    return (list(first) if cycle else order), cycle, repeated


TABLE_COLUMNS = {
    "floor": ("Floor Name",),
    "table_name": ("Table", "Name"),
    "seats": ("Capacity", "Number of Seats"),
    "shape": (),
    "x_px": ("X",),
    "y_px": ("Y",),
    "width_px": ("Width",),
    "height_px": ("Height",),
    "lightspeed_table_reference": ("Source ID", "Table Reference"),
}


def read_tables(file):
    if not file:
        return []
    required = ("floor", "table_name", "seats", "shape", "x_px", "y_px", "width_px", "height_px")
    tables = list(csv_rows(file, TABLE_COLUMNS, required))
    seen = set()
    for table in tables:
        label = (table["floor"], table["table_name"])
        if not all(label) or label in seen:
            raise MigrationError(f"{file.name}: missing or duplicate floor and table label {label!r}")
        seen.add(label)
        table["seats"] = str(integer(table["seats"], f"{label} seats"))
        for dim in ("x_px", "y_px", "width_px", "height_px"):
            amount = money(table[dim], f"{label} {dim}")
            if amount < 0 or (dim in {"width_px", "height_px"} and not amount):
                raise MigrationError(f"{label}: invalid {dim}")
            table[dim] = format(amount, "f")
    return tables


def read_notes(file):
    if not file:
        return []
    columns = {"instruction": ("Group",), "selection_type": (), "choice_order": ("Order",), "choice": ("Note",)}
    return list(csv_rows(file, columns, ("instruction", "choice")))
