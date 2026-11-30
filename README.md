# Restaurant POS → Odoo migration

A reusable workflow for moving a restaurant POS setup into Odoo 20. It starts with the source vendor’s documentation and the target’s version and modules, then takes a read-only snapshot, prepares ordered imports, records live configuration, and compares the result with target readbacks. Lightspeed K-Series has a tailored export profile. For another POS, Codex researches the vendor, captures its data and maps it into the shared input format.

## Run a migration in Codex

Clone this private repository with a GitHub account that has access. Run the installer from the clone and start a new Codex chat.

```sh
python3 scripts/install_skill.py
```

```text
$lightspeed-to-odoo Migrate [restaurant] from [source POS and location or export path] to [Odoo database URL]. Save the run in [folder].
```

Use the same run folder to resume. For a plan-only pass, say so in the invocation. The skill coordinates the live actions using authorized vendor interfaces. The Python runner works locally on the resulting files and can also be used without Codex. See [CLI inputs and artifact format](skills/lightspeed-to-odoo/references/data-contract.md).

For prepared exports from another POS, select the normalized profile and give the source a name.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py run --run-dir runs/location \
  --name 'Restaurant name' --source-profile normalized --source-system 'Source POS name' \
  --source /path/to/normalized-exports --target https://odoo.example.invalid
```

## Progress dashboard

The runner creates a self-contained `migration-progress.html` based on the migration dashboard layout. **Migration progress** shows filterable status counts and expandable checks with evidence. **Ready now** also surfaces actionable substeps inside open tasks. **Materials setup & requirements** tracks physical equipment, site dependencies and new hardware issues. Refresh the page after the run saves an update.

The repository includes a [generated example dashboard](examples/demo-report/migration-progress.html) for a fictional restaurant. Open the HTML from a clone to use its filters, tabs and local evidence links. To regenerate the example in a separate folder, run:

```sh
python3 -B examples/demo.py --run-dir runs/demo
```

## Operator guides

| Stage | Guide |
| --- | --- |
| Confirm scope and read version-specific guidance | [Scope and documentation intake](docs/01-scope-and-documentation.md) |
| Discover and normalize a new source POS | [Source discovery and normalization](skills/lightspeed-to-odoo/references/source-discovery.md) |
| Collect the catalog, menus and configuration read-only | [Export Lightspeed](docs/02-export-lightspeed.md) |
| Choose native CSV, supported forms or the official API | [Import and read back in Odoo](docs/03-import-odoo.md) |
| Recreate numbers, aliases, geometry and booking capacity | [Floor plans and tables](docs/04-floor-plans.md) |
| Configure registers, taxes, modifiers, appointments and more | [Restaurant POS configuration](docs/05-restaurant-pos.md) |
| Set up ePOS, IoT, receipts, kitchen routing and drawers | [Printers and preparation](docs/06-printers-and-preparation.md) |
| Set up terminal providers, Viva.com, callbacks and fiscal dependencies | [Payments and fiscal](docs/07-payments-and-fiscal.md) |
| Resolve differences and hand off the site | [Verification and cutover](docs/08-verify-and-cutover.md) |

Use the [operational parity checks](skills/lightspeed-to-odoo/references/operational-parity.md) for restaurant edge cases and the [production and equipment handoff](skills/lightspeed-to-odoo/references/site-handoff.md) for activation, reuse and commissioning decisions. Both ship with the installed skill.

Use Python 3.10 or newer on macOS or Linux for the local runner. Run `python3 -B -m unittest discover -s tests` to verify the synthetic workflow, versioned documentation, dashboard generation, and readback checks.

Keep live runs in the ignored `runs/` directory or in a separate private workspace. Share this repository with collaborators for the code and guides. Share each restaurant’s evidence folder through that project’s authorized location.
