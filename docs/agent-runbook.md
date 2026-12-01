# Migration runbook

Use this runbook to carry out or audit a restaurant POS migration to Odoo. The user’s request and existing conversation establish the restaurant and scope.

## Access and prerequisites

Open this private repository through authorized GitHub access or an existing checkout. Generating artifacts requires a writable workspace and Python 3.10+ on macOS or Linux. Live migrations also need authorized access to the vendor interfaces used for export, import and verification.

Start with the conversation, shared exports and any matching `migration.json`. If the link arrives without the migration details, ask together for whichever of the restaurant, source POS or export folder, Odoo destination and requested mode are missing. Resume a matching run when one is available.

With source exports in hand and Odoo access pending, validate the source and generate the plan and dashboard. Keep target application and verification waiting. With target access and source data pending, confirm the destination, modules and inventory while requesting the missing export. Record the specific access or data needed to proceed.

## Set up the runner

Check the Python runtime before running the toolkit. The runner uses Python’s standard library, including `fcntl`, and the dashboard is a standalone HTML file.

```sh
python3 -B - <<'PY'
import fcntl
import sys

if sys.version_info < (3, 10):
    raise SystemExit("Python 3.10 or newer is required.")
print(sys.version.split()[0])
PY
```

Use the existing runtime when this passes. If Python is missing or too old, provision Python 3.10 or newer through the workspace’s approved runtime or package manager, then repeat the check using that interpreter. If `fcntl` is unavailable, use a supported macOS or Linux workspace. Request any specific installation permission you need and continue with the work the current access allows.

For live work, use the agent’s supported browser tools or authorized vendor APIs. If a source-specific converter requires an additional package, install it in an isolated environment and record the package and version in the run notes.

## Instructions for the agent

Use the tools available to carry out each authorized step. For a live migration, apply and verify scoped changes in Odoo. For a plan or audit, prepare the artifacts and findings. Keep the source POS read-only. Use authorized sign-ins or interfaces, keep credentials in the service or approved secret store, and keep merchant data in the approved run workspace. Run shell commands from the repository root.

1. **Confirm which restaurant and systems you’re working on.** Confirm the source edition and location, intended Odoo database, company, version and register, and whether the request authorizes live changes. [Scope and documentation intake](01-scope-and-documentation.md)
2. **Create or resume a run folder.** Keep it under the ignored `runs/` directory or in an approved private workspace. Initialize the dashboard using the commands below and share its path early. Reuse the same folder and stable IDs when resuming.
3. **Read the official documentation first.** Review `output/documentation-index.md` and the official docs for the actual source, Odoo release, installed or planned modules, and relevant equipment providers. Add public source references to `documentation.source_references`. Save dated findings in `evidence/vendor-docs.md`, including the supported export and import routes, module-specific decisions and open questions. Record the documentation task with this evidence. [Documentation checklist](../skills/lightspeed-to-odoo/references/documentation-intake.md)
4. **Capture and reconcile the source.** Keep originals and use a separate normalized copy where needed. Gather active and archived products, menus, floors and tables, taxes, modifiers, routing and the in-scope register and hardware settings. For Lightspeed K-Series, use the tailored procedure. For another POS, research what the vendor exposes and adapt it to the CSV contract. Confirm source counts, identities and relationships. Record gaps where settings or evidence are unavailable. [Lightspeed export](02-export-lightspeed.md) · [Other sources](../skills/lightspeed-to-odoo/references/source-discovery.md) · [CSV contract](../skills/lightspeed-to-odoo/references/data-contract.md)
5. **Prepare the Odoo imports.** Confirm company, currency, tax basis, product and category mappings, and destination scope. Export the existing Odoo inventory into each stage’s `before` path. Resolve identity collisions and adopt existing External IDs only when the record is confirmed. Rerun the compiler and use `output/import-plan.json` for the current inputs, paths and dependencies. Its bundled import schema targets Odoo 20. [Odoo import procedures](03-import-odoo.md)
6. **Apply the authorized changes in order.** Complete tax and other target prerequisites first. Use POS categories before product templates, and floors before tables. Apply only the current revision’s ready files after Odoo Import **Test** passes. Use a supported Odoo form, editor or documented API where appropriate. Read back each change and resolve differences before dependent stages. After an interrupted import, check the target state before retrying. Configure and verify the actual register, menu, floor layout, presets, modifiers, preparation, receipts and other in-scope settings. Discuss proposed workarounds that change the restaurant’s workflow. [Restaurant configuration](05-restaurant-pos.md) · [Operational parity checks](../skills/lightspeed-to-odoo/references/operational-parity.md)
7. **Verify and hand off.** Capture fresh, independent Odoo exports into the plan’s `after` paths. Rebuild the comparison and reconcile missing, extra or changed records. Verify affected behavior in the register and attach evidence for manual checks. Track production activation, printer, drawer, terminal and fiscal dependencies as applicable. Keep the dashboard current as you work. [Verification and cutover](08-verify-and-cutover.md) · [Production and equipment handoff](../skills/lightspeed-to-odoo/references/site-handoff.md)

## Run the toolkit

Replace the example restaurant and URL with the confirmed values. The first command starts a Lightspeed K-Series run.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py run --run-dir runs/example-bistro \
  --name 'Example Bistro' --target https://odoo.example.invalid
```

For another POS, use the normalized profile. This example points to an existing folder of normalized exports.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py run --run-dir runs/example-bistro \
  --name 'Example Bistro' --source-profile normalized --source-system 'Example POS' \
  --source /path/to/normalized-exports --target https://odoo.example.invalid
```

Omit `--source` to stage exports in the run’s `source/` directory. Add `--modules` with the applicable topics, such as `preparation,printers,payments,appointments`. Fill `migration.json` with the observed values and rerun after saving exports or readbacks.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py run --run-dir runs/example-bistro
```

Record live work with `record`. For example, the following command records dated findings saved in `runs/example-bistro/evidence/vendor-docs.md`.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py record --run-dir runs/example-bistro \
  --task documentation --status verified --summary 'Confirmed the supported export and import paths.' \
  --evidence evidence/vendor-docs.md
```

Use `--check` to record a substep on an existing task. Keep physical equipment and connection work under **Materials setup & requirements**. Refresh the HTML after each update. See the [progress and evidence commands](../skills/lightspeed-to-odoo/references/data-contract.md#progress-and-evidence).

## What to deliver

1. Link the run’s `migration-progress.html`, `output/import-plan.json` and `output/verification.json`. Keep the supporting source snapshot, dated documentation and target readbacks in the authorized run folder.
2. Summarize the confirmed source and destination, what was applied, and what the independent target evidence verified. A prepared CSV shows readiness. An actual target export or an observed setting supports verification.
3. List the decisions or dependencies still open, the person or access needed, and the evidence that will close each one. On access failure, finish the independent work and identify the specific action that remains blocked. Use the same run folder when the work resumes.

## Try the dashboard

**Migration progress** shows filterable status counts and expandable checks with evidence. **Ready now** also surfaces actionable substeps inside open tasks.

The repository includes a [generated example dashboard](../examples/demo-report/migration-progress.html) for a fictional restaurant. Open the HTML from a clone to use its filters, tabs and local evidence links. The following command regenerates the example in a separate folder.

```sh
python3 -B examples/demo.py --run-dir runs/demo
```

## Operator guides

| Stage | Guide |
| --- | --- |
| Confirm scope and read version-specific guidance | [Scope and documentation intake](01-scope-and-documentation.md) |
| Discover and normalize a new source POS | [Source discovery and normalization](../skills/lightspeed-to-odoo/references/source-discovery.md) |
| Collect the catalog, menus and configuration read-only | [Export Lightspeed](02-export-lightspeed.md) |
| Choose native CSV, supported forms or the official API | [Import and read back in Odoo](03-import-odoo.md) |
| Recreate numbers, aliases, geometry and booking capacity | [Floor plans and tables](04-floor-plans.md) |
| Configure registers, taxes, modifiers, appointments and more | [Restaurant POS configuration](05-restaurant-pos.md) |
| Set up ePOS, IoT, receipts, kitchen routing and drawers | [Printers and preparation](06-printers-and-preparation.md) |
| Set up terminal providers, Viva.com, callbacks and fiscal dependencies | [Payments and fiscal](07-payments-and-fiscal.md) |
| Resolve differences and hand off the site | [Verification and cutover](08-verify-and-cutover.md) |

## Optional Codex installation

For repeated work in Codex, run `python3 scripts/install_skill.py` from the checkout. Then start a chat with `$lightspeed-to-odoo` and the same migration request. The README and scripts can also be used directly by other tool-enabled agents.

Run `python3 -B -m unittest discover -s tests` to verify the synthetic workflow, versioned documentation, dashboard generation and readback checks.
