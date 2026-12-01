# Export Lightspeed K-Series read-only

Select `--source-profile lightspeed-k-series` for this layout. A new run can also recognize the existing nested K-Series export folders when given their parent directory with `--source`.

## Prepare a dated snapshot

Select the source location in Back Office. Note the local timestamp, business location, data visibility, and active register configuration for each device. Use reads, exports and screenshots. Do not import into Lightspeed, archive or change existing records, reload device configurations or alter menus during the migration. Keep the original downloaded files and store normalized copies separately. Treat exports of customers, staff, transactions, balance details and device identifiers as private run evidence.

## Export the catalog and menus

1. Open **Menu → Item list → Export** and choose the Lightspeed-formatted file. Record the item count and preserve each SKU as text, including leading zeros. Verify the finished export has SKU, name, item type, accounting group or department, default selling price and cost. Capture barcode, modifiers and button text if present. [Lightspeed item export](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804656109-Importing-and-exporting-items-in-bulk)
2. Capture the archive separately. Compare the active and archived counts and SKU sets before planning. If an export from the archive view repeats the active file, take a separate approved export or transcribe the archived rows from the authorized view with their state, price type and original SKU. The runner detects overlapping SKUs. A header-only archive is evidence of an empty archive only after the source view confirms it.
3. For each register menu in use, open **Menu → Menu management**, choose the menu and export from **More actions**. Record visible screen order, placement order within each screen, repeated placements, button caption, color and submenus when present. Compare the CSV with the rendered menu. Keep product identity by SKU when the same SKU is on multiple screens. [Lightspeed menu export](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804605430-Importing-and-exporting-menus)
4. Check each nonstandard item in the source item configuration. Store the original parent/choice links, modifier prices, open-price or no-price mode, tax overrides, product type, stock or recipe relationships and availability constraints. A blank price needs evidence of the underlying pricing mode. Preserve explicit prices, including zero.

## Capture the parts outside item CSVs

| Capture | What to save |
| --- | --- |
| POS configurations and devices | Active assigned menu, default order profile, direct/table order behavior, devices and shared service roles. [Lightspeed POS configurations](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804606610-Managing-and-understanding-POS-configurations) |
| Tax settings and order profiles | Department mappings, rates and exceptions, gross or net price basis, how a representative dine-in/takeaway cart calculates VAT, and any supported online profiles. [Lightspeed tax settings](https://k-series-support.lightspeedhq.com/hc/en-us/articles/4416571901211-Managing-tax-settings) · [Order profiles](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804657389-About-order-profiles) |
| Production centers | Center names, department and item assignments, print profiles, printing trigger, course and cancellation handling, receipt copy settings, and centers with no active routes. [Lightspeed production centers](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804658689-Managing-production-centers) |
| Floor plans | Named floor, table ID or label, capacity, shape, position and decor. Save editor and service display images if geometry is unavailable. [Lightspeed floor plans](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804656709-Creating-and-managing-floor-plans-and-tables) |
| Preparation instructions | Group and ordered choices, required or optional selection, any limits and item or category attachment |
| Devices, printers and payments | Connection type, model and variant, route mapping, device roles, manual/card/integrated methods, and known physical dependencies. Capture approved identifiers locally. [Lightspeed printing](https://k-series-support.lightspeedhq.com/hc/en-us/articles/4403006478107-How-printing-works) |
| Receipts, reservations and rules | Sample receipt/header/footer, booking hours and capacity, branding sources, active promotions, loyalty, employees and permissions as scoped |
| Reports and balances | Agreed reporting period and representative product-mix line with quantity, gross sales, tax and recorded cost. Obtain transaction or balance exports only for an agreed transfer or reconciliation scope. |

Where the Back Office only has a view, record its navigation, date, row count and any intentionally unavailable fields. If an approved K-Series API client already exists, scope it to the merchant’s approved read permissions and available endpoints. Confirm paging, source location and coverage from the API documentation and reconcile counts with the Back Office. [Lightspeed API authorization](https://api-portal.lsk.lightspeed.app/quick-start/authentication/v1-authentication/v1-authorization-overview)

## Stage the input

Use `active-items.csv`, `archived-items.csv`, `menu.csv`, optionally `item-settings.csv`, `tables.csv` and `production-instructions.csv`. Put them under the run’s `source/` or point `--source` at the prepared directory. See [columns and aliases](../references/data-contract.md). Keep the captured operational settings in `evidence/source/` and link them from the corresponding dashboard tasks.

Compare source totals for active and archived SKUs, screens and placements, unique saleable items, and floors, tables and seats. Resolve unknown item types, prices, conflicting barcodes, or menu SKUs that are missing or archived. If data is intentionally excluded, record which records and why. Prepare a fresh delta snapshot before cutover when the business has changed since the original capture.

When a conditional setting remains unknown, follow the evidence for the actual service flow. Use closed receipts for modifier combinations, the VAT report by order profile for effective taxes, and register activation plus report usage for discounts and gift cards. Record the source screen limitation for off-menu search or legacy fiscal hardware until someone can check the deployed device. [Effective source behavior](../references/operational-parity.md#capture-the-effective-source-behavior)
