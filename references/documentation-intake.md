# Documentation intake

Create the run folder and confirm the target’s actual release, hosting plan, company, localization and apps. In Odoo’s Apps list, search `pos_` for discoverable add-ons and inspect the installed/available state, including appointment, accounting, IoT and provider modules relevant to this site. Record the observed technical names when available. Distinguish modules already installed from those the migration needs.

The runner prepares `output/documentation-index.md` before source validation. It always includes catalog transfer, restaurant POS, floors and taxes. The source profile selects applicable vendor links. For a new source, confirm its edition and read-only access options, then add the official source guides as `documentation.source_references` entries with `title` and `url`. Choose extra Odoo and equipment topics using `--modules` or `documentation.extra_modules` in `migration.json`.

| Additional topics | Select when the site uses |
| --- | --- |
| `preparation`, `printers`, `iot` | Order routing, kitchen display, kitchen/receipt printers or an IoT bridge |
| `payments`, `viva` | Integrated payment terminals or the Viva.com integration |
| `appointments`, `self-order` | Table reservations, QR menus or customer ordering |
| `staff`, `loyalty`, `reporting`, `fiscal` | Staff roles, loyalty and gift cards, margin checks or localized fiscal requirements |
| `fiscal-belgium` | Belgian SCE/GKS registration, POS and FDM certification and pairing |

Open the official documents for the confirmed version and selected modules. Read the relevant pages and capture the details that change this restaurant’s workflow. Use the exact version where available and check the target’s UI or schema when a release, localization, plan, or installed add-on changes a path or field. For a provider or localization outside the bundled topics, consult the official vendor or authority before configuring it.

Save `evidence/vendor-docs.md` with the research date, exact Odoo version, installed and planned apps, and the source links actually consulted. For each material decision, write a short paraphrase of the relevant part, the UI/API route or dependency it implies, and any gap that requires local confirmation. Keep the source URLs and dated notes rather than copying vendor articles. Typical decisions include native import versus supported form, floor layout data versus visual recreation, direct ePOS versus IoT, and the provider credential or webhook path.

Record the completed research with the evidence file. If core references are unavailable or the observed module behaves differently, record the affected substep and continue with independent source work. A generated reading list is separate from a completed review.

```sh
python3 "$SKILL_DIR/scripts/migrate.py" record --run-dir "$RUN_DIR" \
  --task documentation --status verified \
  --summary 'Checked the installed modules and recorded the supported setup paths.' \
  --evidence evidence/vendor-docs.md
```
