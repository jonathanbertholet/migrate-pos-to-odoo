# Migration workspace and files

The helper runs locally. It validates source CSVs, prepares native uploads, compares target exports and renders the dashboard. Use the live workflow to obtain the exports, apply the imports and verify the restaurant configuration. Keep run directories containing merchant data in approved workspaces.

## Source snapshots

Put the following UTF-8 CSVs in `source/`, or supply a directory with `--source`. Preserve the source originals and capture dates. Where normalization is needed, save a separate CSV and retain the supporting export or screenshot. Money columns use plain amounts and a decimal point or decimal comma. Preserve SKU leading zeros.

| File | Fields |
| --- | --- |
| `active-items.csv` | `name,type,price,cost,department` and an `item_key` or `sku`. Optional `barcode,price_mode,parent_item_key,parent_sku,button`. Recognized types include article/item, sub-item/modifier, and combo. Explicitly capture manual and no-price records. |
| `archived-items.csv` | `name,price,cost,department` and an `item_key` or `sku`, with `type,barcode,price_mode` when available. Use a header-only file for a confirmed empty archive. |
| `menu.csv` | `screen` and the matching `item_key` or `sku` in native order. Optional `menu,position,button,color,style,price_mode`; position is one-based within a screen. File order determines the order of screens. |
| `item-settings.csv` | `setting,value` and the matching `item_key` or `sku` supplement pricing modes, for example `Price Mode` and `Manual Price`. Use the native pricing mode or an explicit normalized value. |
| `tables.csv` | `floor,table_name,seats,shape,x_px,y_px,width_px,height_px,source_table_reference`. The reference is optional and preferred for identity. Legacy `lightspeed_table_reference` is accepted. Keep pixel geometry and table labels for the layout editor. |
| `production-instructions.csv` | `instruction,choice` with optional `selection_type,choice_order`. Group metadata and choice order are retained for setup. |

Use `item_key` for the source item or variant identity when it differs from SKU. It is also suitable for items without a stock code. Use that key in all related input files and mapping overrides. `sku` maps to the Odoo internal reference, and a source without a SKU can leave it blank. A SKU by itself supplies both values. Keep identifiers as text.

The normalized profile takes the flat file names. The Lightspeed K-Series profile also recognizes its export folders `01 Catalog`, `02 POS Menu`, `03 Floor Plans` and `04 POS Configuration` and native English and French aliases. Preserve additional source fields in the snapshot and use them during live configuration. Blank catalog cost is represented as zero in the plan. Investigate material missing cost before claiming margin parity.

## Mappings and revision

The first run creates `migration.json` and `output/documentation-index.md`. Fill the configuration with observed settings before the first target inventory. It records scope, stable record identity, and mapping choices without secrets.

- `source.menu` selects a menu when the input names several. `source.include_archived`, `source.include_floors`, and `source.include_preparation_notes` default to `true`. Change them after agreement or evidence that the feature is out of scope. Set `source.catalog_only` for a catalog run with no menu membership or POS saleability.
- New runs default to `normalized`. The runner recognizes a known nested K-Series export layout when starting with that folder and no explicit source name or profile. Set `--source-system 'Source POS name'` and select `--source-profile` when you need a specific layout. Older saved runs without a `source.profile` field use the `lightspeed-k-series` layout.
- `documentation.extra_modules` selects extra Odoo and equipment topics for the index. Set them with `--modules preparation,printers,payments,viva,appointments` or edit the saved configuration. Add the source vendor’s public official links in `documentation.source_references` as `{"title": "Export documentation", "url": "https://docs.example.invalid/export"}` entries. Record completed research in the `documentation` task with evidence.
- Complete `target.url`, `version`, `company_id` (an External ID), `currency` and `prices_include_tax`, and confirm the source currency and tax price basis. The provided native model schema targets Odoo 20. The plan links the `before` and `after` CSV paths scoped to the database URL, version and company.
- In `mapping.taxes_by_department`, list one or more actual Odoo tax External IDs by source department. `mapping.taxes_by_sku` overrides this by source item key, or by SKU when SKU supplies identity. `[]` means explicitly untaxed. Configure the service-profile fiscal mappings separately. `routing_by_department` maps departments to optional preparation-only POS category names.
- `mapping.manual_prices` supplies an explicitly chosen Odoo base price by item key for manual-price products. Use zero when verified with the approved target price-entry workflow. Unmapped manual-price products stay out of the saleable menu. `include_off_menu` defaults to `false`. Set `accept_menu_order_difference` after a decision about conflicts that Odoo’s shared sequence cannot express.
- Stable External IDs use the run namespace and the source identity. To adopt an existing record, use the corresponding `category_ids`, `product_ids`, `floor_ids`, or `table_ids` mapping after confirming identity. Category keys use `menu:<screen>` or `route:<name>`. Product keys use the source item key or SKU fallback, floor keys use name, and table keys use the compact JSON pair `["floor","source reference or label"]`. `table_numbers` can override the numeric assignment by planned table External ID. Keep `table-numbers.json` with the run for stable assignments on resume.

Changing config or source inputs creates a new revision. Use the paths from the current `output/import-plan.json`. `drafts/` files need corrections before import. Run Odoo’s Import Test on `imports/` files before applying them to the agreed target. The verification report reflects the readbacks you supplied. Get fresh readbacks after target changes, including live configuration changes that affect imported fields.

## Odoo inventory and readbacks

Before applying a stage, export the target inventory under its `before` path. After applying it, export again under `after` with all fields from the stage CSV. Keep an unmodified target export as evidence if normalizing its field labels or reshaping its relations. Odoo exports some many-to-many values across several rows. Normalize them to comma-separated External IDs in one row per record, checking full coverage.

| Stage | Minimum `before` fields |
| --- | --- |
| `pos-categories` | `id,name` |
| `products` | `id,default_code,barcode` |
| `floors` | `id,name` |
| `tables` | `id,floor_id/id,table_number` |

Use `id` for the record’s External ID. Verify the scope includes every expected record, archived rows, and other records that can collide or belong to the migration namespace. Never substitute the planned file for a target export. The comparison normalizes numbers, Boolean labels and the order of many-to-many IDs. It reports missing rows, per-field drift, conflicting identities and extra records from the run namespace. Use current target evidence to decide whether to update, archive, or leave any extra records.

## Progress and evidence

The script rebuilds `migration-progress.html`, `output/documentation-index.md`, `output/import-plan.json` and `output/verification.json` for both `run` and `record`. The HTML opens locally without a server. Refresh the page after the script saves an update. Each task expands to show resolved and open substeps. **Ready now** includes actionable substeps of tasks that are still waiting or in progress. Equipment tasks appear in **Materials setup & requirements**. Share the whole run directory with authorized collaborators if they need the linked evidence.

```sh
python3 "$SKILL_DIR/scripts/migrate.py" record --run-dir "$RUN_DIR" \
  --task printers --status waiting --summary 'Waiting for the kitchen printer LAN address.'
python3 "$SKILL_DIR/scripts/migrate.py" record --run-dir "$RUN_DIR" \
  --task printers --check route-categories --status verified \
  --summary 'Matched the target category assignments to the source routes.' \
  --evidence evidence/target/preparation-routes.md
```

Each verified manual step needs an existing evidence file inside the run. Targets and blocked tasks can use `pending`, `in_progress`, `waiting`, `discussion`, `ready`, `verified`, or `excluded`. Add a new issue with a kebab-case `--task`, `--title` and `--section configuration` or `--section equipment`. Recheck manual evidence if a migration revision changes. Source and import task outcomes come from validation and actual readbacks.
