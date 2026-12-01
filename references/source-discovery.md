# Adapt a restaurant POS source

## Identify what the source can expose

Confirm the vendor, product edition, release, site and permissions. Per source, read the first-party export and API guides and check the merchant’s available menus. Use a vendor export, authorized read-only API, or read-only screen inspection as appropriate. Record and link the actual supported path, retrieval date, site coverage and any fields that only appear in the app. Preserve originals under `evidence/source/` and keep source settings read-only.

Create a run with `--source-system 'Source POS name'` to use normalized exports. For K-Series native exports, select `--source-profile lightspeed-k-series` and follow the tailored extraction steps. Save the source vendor’s official pages in `documentation.source_references` and record decisions and inaccessible fields in `evidence/vendor-docs.md`. [Lightspeed K-Series extraction](live-workflow.md#lightspeed-k-series)

## Map the observed fields to the shared contract

Work from that vendor’s actual schema. Write a field map and, when needed, a small repeatable conversion from the preserved originals. Record the original field, transformation, unit and location scope. Use the result as `source/` or point `--source` at the prepared CSV directory. [CSV and readback contract](data-contract.md)

| Source area | What to map or capture |
| --- | --- |
| Products and variants | Preserve original item or variant IDs, stock codes, status, prices in the actual currency and units, costs, tax groups and saleability. Write an explicit `item_key` if there is no reliable SKU or if the source has stable IDs independent of SKU. Keep the existing SKU in `sku` when present. |
| Modifiers, combos and order types | Capture parent and choice keys, allowed combinations, surcharges, minimum and maximum selections, course or kitchen routing, and the behavior of item, service and price profiles. Store detailed relationships in evidence for Odoo’s native setup. |
| Menus and floors | Map location and device menu assignments, screen and placement order, table IDs and capacities. Record the coordinate frame and mark geometry measured from screenshots. Keep separate evidence for nested menus or conflicts in shared product ordering. |
| Operational settings | Capture route and receipt examples, printer and payment connections, local fiscal needs, bookings, privileges, and active or disabled discounts and loyalty rules as scoped. Record the source’s evidence and any settings that require on-site confirmation. |

Use the same `item_key` in the catalog, menu and supplemental settings. It supplies stable import identity even for products with an empty SKU. Where a destination product already exists without a common SKU or barcode, use source and target evidence to decide whether to adopt its External ID. Before loading, reconcile active/archive counts, IDs, money units, tax basis, menu placements and floor capacity against the source. Record unknowns and ask for evidence before filling a field that affects sales, tax or routing.

## Reuse a repeatable profile

A recurring source can get its own named input profile once there is a real export to validate. Capture its official links, file layout, field aliases and read-only workflow. Add a sanitized fixture showing successful mapping and any source-specific failure, such as a repeated archive or a price stored in cents. Reuse the same Odoo import, evidence and dashboard stages after normalization.
