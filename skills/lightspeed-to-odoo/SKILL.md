---
name: lightspeed-to-odoo
description: Run or resume a Lightspeed Restaurant K-Series to Odoo 20 POS migration. Use for version-specific vendor documentation intake, read-only source export, ordered Odoo imports, restaurant and hardware configuration, a generated HTML dashboard, and target readback verification.
---

# Lightspeed to Odoo

Run the migration through the available tools. Start from the named Lightspeed location or an existing export and the intended Odoo database, company, and register. Keep Lightspeed read-only. Treat requests to prepare or audit as such. For a live migration, apply scoped changes to the authorized target and verify them there.

1. Create or resume a dedicated directory per restaurant and target. Run the bundled script right away to publish `migration-progress.html`, then share that path. Use this directory for source files, mappings, target readbacks and migration evidence.
2. Confirm the target version and modules installed or needed. Open and read the relevant official Odoo, Lightspeed and provider pages in `output/documentation-index.md`. Save dated findings and source URLs in `evidence/vendor-docs.md`. Use [documentation intake](references/documentation-intake.md) to select topics and record evidence before planning live changes.
3. Capture the active and archived catalogs, register menus, floor layouts, and relevant settings from today’s source. Take existing exports as inputs and fill their evidence gaps. Use [the live workflow](references/live-workflow.md) for navigation and [the data contract](references/data-contract.md) for file formats.
4. Ground the mapping in the observed target company, currency, taxes, and service profiles. Export the target inventory before creating or updating records. Rerun the script, read `output/import-plan.json`, and resolve blocked stages. Use only the current revision’s files.
5. Load in dependency order. For each ready stage, map the native fields, use Odoo Import **Test**, apply the approved rows, and independently read them back. Rerun the script and follow up on differences before applying dependent stages. Use the supported Odoo forms or provisioned official API for records that lack an import action.
6. Apply and read back the remaining register, layout, modifiers, preparation, receipt, and other in-scope settings. See [operational parity checks](references/operational-parity.md) for proof from closed source receipts, effective VAT, staff versus public bookings, receipt branding, and preparation and margin checks. Record each decision, verified substep, and open dependency as it happens. Discuss native differences before implementing a workaround.
7. Check [production and equipment handoff](references/site-handoff.md) before arranging the switch. Confirm the production subscription and equipment reuse decisions. Put physical printer, terminal, drawer, and fiscal connections in the dashboard’s Materials tab. Keep routine staff training apart from migration work.
8. Reconcile source counts, target readbacks, live behavior affected by the migration, and every dashboard task. Report which scope is verified and any remaining owner decisions, platform differences, or on-site dependencies. Resume from the same directory to close these when evidence becomes available.

Use the `scripts/migrate.py` path relative to this skill’s directory. The script runs locally with Python 3.10+ on macOS or Linux and builds the dashboard even while exports or mappings are pending.

```sh
python3 "$SKILL_DIR/scripts/migrate.py" run --run-dir "$RUN_DIR" \
  --name "$RESTAURANT" --target "$ODOO_URL" --modules preparation,printers,payments
python3 "$SKILL_DIR/scripts/migrate.py" run --run-dir "$RUN_DIR"
```

Add `--source` when using an existing directory with exports. Select optional documentation topics for the actual site. Do the live actions through an available authorized app or official interface. Keep account credentials, tokens, and customer data out of the dashboard and the shareable skill package.
