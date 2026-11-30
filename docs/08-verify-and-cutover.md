# Verification, progress and cutover

## Verify each kind of result

| Area | Evidence to keep |
| --- | --- |
| Documentation intake | Exact release and modules, dated official references and decisions for the supported setup paths |
| Source | Location and capture date, original exports, coverage counts, measured versus stored floor geometry, and unresolved source details |
| Imported models | Before inventory, import Test, current import revision, independent after exports and the field-level verifier report |
| Live configuration | Reloaded register settings and evidence for menu, floor aliases/spacing, tax presets, modifiers, routing, receipts, bookings and other in-scope settings |
| Production access | Confirmed activation plan for the configured database, required apps, and trial expiry where applicable |
| Materials | Device settings, provider provisioning, connection or callback state, and physical evidence from the deployed register where applicable |

For catalog parity, compare active and archive coverage, SKU and barcode uniqueness, sale and POS flags, prices and costs, department tax IDs, menu tiles and order. For floors, compare floor/table counts, aliases, positions and seats. Compare representative migrated business behavior, such as a takeaway cart or an open-price modifier, against the same source scenario. Keep routine staff training and checks of unchanged native functionality out of the migration tally.

Resolve differences in `output/verification.json`. When a model lacks full export support, record the actual field evidence and explain its limitations instead of supplying a copy of the import file. Any change to the live target after a readback needs fresh evidence for the affected stage.

## Update the dashboard during the run

Use `run` when new source files, settings or target readbacks arrive. Use `record` for live tasks and substeps. Verified records require evidence inside the run directory. The dashboard shows the difference between completed substeps and remaining work, including deferred workarounds.

```sh
python3 -B skills/lightspeed-to-odoo/scripts/migrate.py record --run-dir runs/location \
  --task printers --status waiting --summary 'Kitchen route saved. Awaiting the site network check.'

python3 -B skills/lightspeed-to-odoo/scripts/migrate.py record --run-dir runs/location \
  --task printers --check kitchen-route --status verified \
  --summary 'Confirmed the kitchen printer record and category coverage.' \
  --evidence evidence/target/kitchen-route.md
```

Add a newly found device issue with its own `--task`, `--title` and `--section equipment`. It will appear in **Materials setup & requirements**. Use `discussion` for a native difference that needs approval and `excluded` for an agreed scope exclusion. Refresh the HTML to see changes. Keep any evidence files referenced by the dashboard with the run.

## Prepare the handoff

1. Confirm when the owner wants to switch, which locations and devices are included, who can inspect equipment, and the fallback if the cutover is interrupted. Confirm production activation on the configured database and check existing open POS sessions and bookings before any final configuration change. [Production handoff](../skills/lightspeed-to-odoo/references/site-handoff.md)
2. Compare a final authorized Lightspeed snapshot to the original. Rebuild for material updates, keep stable IDs, and recheck the affected imports and operational settings. Leave Lightspeed available according to the agreed transition plan.
3. Confirm what is verified, what remains open, any agreed native differences, and which on-site prerequisites affect launch. Keep pre-update target exports and approved recovery instructions with the run. Keep historical orders, balances and any financial opening work within their separately agreed scope.
4. Share the dashboard and relevant evidence through the restaurant’s authorized workspace. For every open item, record the affected register or device, the missing decision or value, and the verification step that will close it. The repository’s synthetic sample is a separate walkthrough anyone with repo access can use.
