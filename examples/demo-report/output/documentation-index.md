# Vendor documentation for this migration

Source system · Lightspeed K-Series

Target 20.0. The bundled reading list uses the Odoo 20.0 documentation and model sources.

Open the relevant pages and save dated findings in `evidence/vendor-docs.md` before planning live work. Record the installed or planned modules, any tenant-specific differences, and the import or configuration route you verified.

## Catalog, menus and data transfer

Which exports include the active and archived catalog, menu positions and price modes? Which fields and import methods are exposed by the target?

- [Lightspeed · Item exports](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804656109-Importing-and-exporting-items-in-bulk)
- [Lightspeed · Menu exports](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804605430-Importing-and-exporting-menus)
- [Lightspeed · K-Series API client authentication versions](https://api-portal.lsk.lightspeed.app/quick-start/authentication/migration-guides/v2-migration-faq)
- [Odoo · Import and export data](https://www.odoo.com/documentation/20.0/applications/general/export_import_data.html)
- [Odoo · External JSON-2 API](https://www.odoo.com/documentation/20.0/developer/reference/external_api.html)

## Restaurant register and service

Which devices use each register and menu? How do dine-in, takeaway, shared orders and preparation work on the intended register?

- [Lightspeed · POS configurations](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804606610-Managing-and-understanding-POS-configurations)
- [Lightspeed · Order profiles](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804657389-About-order-profiles)
- [Odoo · Restaurant features](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
- [Odoo · Product attributes and variant creation](https://www.odoo.com/documentation/20.0/applications/sales/sales/products_prices/products/variants.html)

## Floor plans and tables

Which floor, label, capacity, shape and layout values can be extracted, imported or recreated in the editor?

- [Lightspeed · Floor plans and tables](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804656709-Creating-and-managing-floor-plans-and-tables)
- [Odoo · Floor plan editor](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#floor-plan-configuration)
- [Odoo · Odoo 20 floor and table models](https://github.com/odoo/odoo/blob/20.0/addons/pos_restaurant/models/pos_restaurant.py)

## Taxes and service profile mapping

Are source prices tax-inclusive? Which target taxes and fiscal positions handle each service profile and SKU exception?

- [Lightspeed · Tax settings](https://k-series-support.lightspeedhq.com/hc/en-us/articles/4416571901211-Managing-tax-settings)
- [Lightspeed · Tax calculation and rounding](https://k-series-support.lightspeedhq.com/hc/en-us/articles/5533658022043-Understanding-taxes)
- [Odoo · Taxes](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes.html)
- [Odoo · Fiscal positions](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes/fiscal_positions.html)

## Preparation, courses and displays

How are products routed to centers, and how do notes, courses and cancellations reach the kitchen?

- [Lightspeed · Production centers](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804658689-Managing-production-centers)
- [Odoo · Preparation display](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/preparation.html)
- [Odoo · Kitchen printing and restaurant workflow](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#order-printing)

## Receipt, kitchen and bar printers

Which printer variant and transport are supported? How will receipt and preparation jobs, categories, and the drawer be assigned?

- [Lightspeed · How printing works](https://k-series-support.lightspeedhq.com/hc/en-us/articles/4403006478107-How-printing-works)
- [Lightspeed · Printer setup](https://k-series-support.lightspeedhq.com/hc/en-us/articles/11242027744539-Setting-up-a-printer)
- [Odoo · Receipt printers, ePOS and local access](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/configuration/epos_printers.html)
- [Odoo · Kitchen printing](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#order-printing)

## Payment methods and terminals

What provider and model are approved, and what merchant provisioning, journal and register assignment are required?

- [Odoo · Payment terminal setup and providers](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/payment_methods/terminals.html)
- [Lightspeed · Standalone payments](https://k-series-support.lightspeedhq.com/hc/en-us/articles/5028210082715-Standalone-payments)

## Viva.com

How is this terminal activated, which POS credentials belong to this merchant, and which webhook confirms the transaction?

- [Odoo · Viva.com setup for Odoo 20 (Spanish)](https://www.odoo.com/documentation/20.0/es_419/applications/sales/point_of_sale/payment_methods/terminals/viva_com.html)
- [Viva.com · POS API credential types](https://developer.viva.com/getting-started/find-your-account-credentials/pos-apis-credentials/)
- [Viva.com · Transaction Payment Created webhook](https://developer.viva.com/webhooks-for-payments/transaction-payment-created/)

## Table bookings and appointments

How are availability and capacity calculated, and what confirmation, cancellation and reminder messages should the guest see?

- [Odoo · Appointments](https://www.odoo.com/documentation/20.0/applications/productivity/appointments.html)
- [Odoo · Restaurant booking](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
- [Odoo · Email templates](https://www.odoo.com/documentation/20.0/applications/general/email_communication/email_template.html)
