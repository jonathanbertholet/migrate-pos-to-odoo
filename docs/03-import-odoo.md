# Import into Odoo and read records back

## Choose a supported method

| Method | Use when | Evidence |
| --- | --- | --- |
| Native list import | The model exposes an import-capable list and all required fields map. This is the default for bulk catalog work. | Current CSV, Odoo field mapping and **Test** result, import outcome, independent Odoo export |
| Native Odoo form or POS editor | The object has no supported import action, or the settings are register-specific, visual, or exposed only through a configuration form. | Saved record or setting, stable identifier and a view after reload |
| Official JSON-2 API | The target is on a plan that exposes it and provides approved API credentials and methods for the exact model. | Documented model method, scoped request/result, and a separate read of the updated record |

On Odoo Online, the external data API is available on Custom plans. Check the target’s `/doc` before relying on a method. Confirm permissions, `active_test` handling and company context when reading through an approved integration. Obtain real External IDs for records and relations. Numeric database IDs are local to the target. [Odoo import/export](https://www.odoo.com/documentation/20.0/applications/general/export_import_data.html) · [Odoo JSON-2 API](https://www.odoo.com/documentation/20.0/developer/reference/external_api.html)

## Set mappings and inventory the target

1. Confirm the database, company External ID, target release, currency and price basis. Review whether prices are net or gross and verify the target taxes and service profile mapping. Enter the actual tax External IDs by source department, with SKU overrides where applicable. Use an empty assignment only for an explicitly untaxed item.
2. Run the local compiler and inspect `output/import-plan.json`. For each stage, export the indicated `before` fields from Odoo, including archived or shared records that could collide. Use the model list’s **Export** option and enable **Updatable fields only** for the import-compatible External ID. If the model is genuinely empty, store the header-only inventory together with that evidence. For existing rows that may change, preserve a separate, full before export for recovery.
3. Resolve conflicts. The planner checks product SKU and barcode, floor/category name, and floor/table number. Adopt the matching existing External ID only after confirming the record identity. Keep Odoo-specific mappings in `migration.json` and keep source files unmodified.
4. Review product readiness. Compare sample prices and tax IDs, costs, archival states, POS and sale flags, category membership, and POS sequence with source. Validate rows with open prices and modifiers before enabling them for sale. The planned category order is one shared product sequence. Repeated tiles or conflicting per-screen order require a decision.

## Apply in dependency order

| Order | Model | Dependencies and checks |
| --- | --- | --- |
| 1 | `pos.category` | Menu categories and any separation of prep routing. Preserve order and make route categories distinct. |
| 2 | `product.template` | Category and tax IDs must exist. Map `id`, SKU, price, cost, archived/sale/POS flags, company, taxes, POS categories and POS sequence. |
| 3 | `restaurant.floor` | Confirm company/register context and floor names. The register assignment is a separate setup check. |
| 4 | `restaurant.table` | Confirm floor External IDs, table numbers and seat counts. Apply visual layout in the native editor. |

The parallel dependencies are categories before products and floors before tables. Use the stages and actual file paths in the current revision. **Ready** means the local files passed preparation checks. The Odoo importer still needs to validate their mapping and data.

1. Open the intended model in **List** view and choose **Actions → Import records**, or the import option exposed by the installed app. Load the stage CSV. Confirm field names against a real import-compatible export if a translated label or field is ambiguous. Use the technical path or native mapping for relations such as **Sales Taxes / External ID**.
2. Check commas, decimal settings, preserved SKUs, Boolean fields and relationship separators. Inspect an archived row, an explicit zero price or no-tax row, and a row with multiple categories when present. For a field that must clear a target default, confirm the actual import behavior on a scoped test row or use the supported form or API.
3. Run **Test** and correct field or record errors. With the scope and counts confirmed, apply that stage. If a stage cannot be imported, create or update via the supported form or authorized documented API and read the resulting identities back. Record any field the native method could not set.
4. If a load times out or is only partially applied, export the affected target slice before retrying. Keep External IDs stable so a repeat updates the intended records. Review partial, duplicate and changed rows before resuming.

## Capture independent readbacks

Export all in-scope fields after each stage and save the CSV under the stage’s `after` path. Include active and archived rows and any previous migration records. Preserve the export as supplied, then normalize display labels and multi-row relation values into the data contract if needed. Compare by External ID. Purchase, stock, translations, variant values and other data outside the compiled fields need their own evidence when in scope.

Rerun the compiler, open `output/verification.json`, and resolve missing rows, duplicate identities, extra migrated records or differences in a field. With imported levels verified, compare the actual register menu and floor view after reload. Verify the settings that change the way staff serve customers in [Restaurant POS configuration](05-restaurant-pos.md).
