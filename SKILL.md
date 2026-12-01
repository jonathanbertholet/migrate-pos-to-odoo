---
name: migrate-pos-to-odoo
description: Run or resume a restaurant POS migration to Odoo 20 using a matched export profile or normalized source CSVs. Covers vendor documentation, read-only export, ordered imports, restaurant and equipment setup, a progress dashboard, and verification from target readbacks.
---

# Migrate POS to Odoo

Run the migration through the available tools. Start from the identified source POS, its location or an existing export, and the intended Odoo database, company and register. Keep the source read-only. Treat requests to prepare or audit as such. For a live migration, apply scoped changes to the authorized target and verify them there.

1. Identify the source system, edition and location. Create or resume a dedicated directory per restaurant and target. Name the source with `--source-system` and choose a named `--source-profile` when it matches the export layout. Use normalized CSVs for other inputs. Generate `migration-progress.html` as soon as the runner is ready and share its path.
2. Confirm the target version and modules installed or needed. Read the official source vendor, Odoo and provider guides. Update `documentation.source_references` with source-specific links and save dated decisions in `evidence/vendor-docs.md`. Use [documentation intake](references/documentation-intake.md) to record the supported paths and open questions before live changes.
3. Capture the active and archived catalogs, register menus, floor layouts and relevant settings. For a new source, use [source discovery](references/source-discovery.md) to adapt the available exports into [the shared contract](references/data-contract.md). Preserve original files and reconcile the normalized rows and relationships to the source. For Lightspeed K-Series, follow the tailored [export and live workflow](references/live-workflow.md).
4. Ground the mapping in the observed target company, currency, taxes, and service profiles. Export the target inventory before creating or updating records. Rerun the script, read `output/import-plan.json`, and resolve blocked stages. Use only the current revision’s files.
5. Load in dependency order. For each ready stage, map the native fields, use Odoo Import **Test**, apply the approved rows, and independently read them back. Rerun the script and follow up on differences before applying dependent stages. Use the supported Odoo forms or provisioned official API for records that lack an import action.
6. Apply and read back the remaining register, layout, modifiers, preparation, receipt, and other in-scope settings. See [operational parity checks](references/operational-parity.md) for proof from closed source receipts, effective VAT, staff versus public bookings, receipt branding, and preparation and margin checks. Record each decision, verified substep, and open dependency as it happens. Discuss native differences before implementing a workaround.
7. Check [production and equipment handoff](references/site-handoff.md) before arranging the switch. Confirm the production subscription and equipment reuse decisions. Put physical printer, terminal, drawer, and fiscal connections in the dashboard’s Materials tab. Keep routine staff training apart from migration work.
8. Reconcile source counts, target readbacks, live behavior affected by the migration, and every dashboard task. Report which scope is verified and any remaining owner decisions, platform differences, or on-site dependencies. Resume from the same directory to close these when evidence becomes available.

Run `scripts/migrate.py` from this skill’s directory. Check for Python 3.10+ with `fcntl` on macOS or Linux. Provision an appropriate interpreter through the workspace’s approved runtime or package manager when needed. The runner builds the dashboard while exports or mappings are pending.

```sh
python3 -B scripts/migrate.py run --run-dir "$RUN_DIR" \
  --name "$RESTAURANT" --source-system "$SOURCE_POS" --target "$ODOO_URL" \
  --modules preparation,printers,payments
python3 -B scripts/migrate.py run --run-dir "$RUN_DIR"
```

Add `--source` when using an existing directory with exports. Select optional documentation topics for the actual site. Do the live actions through an available authorized app or official interface. Keep account credentials, tokens, and customer data out of the dashboard and the shareable skill package.
