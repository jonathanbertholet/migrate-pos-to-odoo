# Scope and documentation intake

## Identify the migration

Record the source POS, edition, business location and register configurations. Identify the Odoo database address, company, intended register, exact server release, country/localization, currency, language and timezone. Confirm whether the target is staging, a new production database, or an existing production database with products or open POS sessions. Keep one run folder per location and destination scope.

Record the source access method. Use authenticated, read-only views, existing exports or an authorized API client with the merchant’s consent. Use the tailored Lightspeed K-Series profile for that source and the shared normalized profile for other systems. On Odoo, test access to the relevant app menus and distinguish permission errors from modules that are unavailable or uninstalled. Note the deployment and plan because they affect supported API access. [Adapt a new source](../skills/lightspeed-to-odoo/references/source-discovery.md) · [Odoo external API](https://www.odoo.com/documentation/20.0/developer/reference/external_api.html)

Inventory scope with the owner before selecting settings:

| Area | Record |
| --- | --- |
| Registers and stock | Source devices and menus, new register count, active session constraints, whether on-hand stock, units and recipes are in scope |
| Sales data | Active and archived products, assortments, prices and costs, service profiles, historical orders or outstanding balances if explicitly included |
| Restaurant | Floors, table identities and capacities, shifts, notes, courses, preparation centers, permissions, discounts and tips |
| Customer-facing | Approved branding, receipts, reservations, public booking availability and customer messages, QR or kiosk ordering if used |
| Hardware | Receipts, preparation tickets, cash drawer, physical terminals, mobile payments, local network, fiscal equipment and the person who can inspect each device |

## Gather the matching documentation

1. In the target UI, confirm the release and available features. Use **Apps** to inspect the relevant add-ons and search `pos_` for POS-related modules. Record what is already installed, what is available, and what the scope calls for. Check Appointments, Accounting, IoT, loyalty and the selected provider only where relevant.
2. Start the runner immediately so the project has a dashboard and official reading list. Add the actual release and company External ID to `migration.json` as soon as they are confirmed. The bundled schema and Odoo references cover 20.x. If the target uses another release, find its official docs and validate its import schema before applying CSVs.
3. Read the official pages in `output/documentation-index.md` for the modules in scope. Verify official source-specific guides, including which export fields and read-only interfaces are available. Add provider specifics and applicable official fiscal guidance when required.
4. Write `evidence/vendor-docs.md` with a date, the observed version and modules, direct links to the pages read, and a paraphrased decision for each relevant migration path. Record any field or route you confirmed in the target UI. Carry unresolved findings into named tasks and substeps.
5. Mark the documentation task with the evidence file. The dashboard separately shows the generated reading list and the completed review.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py run --run-dir runs/location \
  --name 'Restaurant name' --target 'https://odoo.example.invalid' \
  --modules preparation,printers,payments,viva,appointments
```

Replace the example URL and select only the applicable extra modules. `catalog`, `restaurant`, `floors` and `taxes` are already included. The restaurant’s locale, hosted applications and third-party provider choices belong in the run evidence.

## Document the decisions

Use one line per decision with the observed behavior, intended mapping and the test or readback that will prove it. Examples include using one register on two devices to retain shared open orders, adopting existing Odoo products by External ID, assigning an integer to a lettered table, and determining whether an Epson variant uses direct ePOS or IoT. For non-equivalent features, attach a source example and the proposed Odoo behavior and discuss it before implementing a workaround.

Use the dashboard’s **Materials setup & requirements** tab for each missing IP, merchant activation, physical check or fiscal dependency. Keep scope status separate from hardware connection status so the catalog and configuration can proceed while a device is unavailable.
