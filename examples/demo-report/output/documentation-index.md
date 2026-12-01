# Vendor documentation for this migration

Source system · Example POS

Target 20.0. The bundled reading list uses the Odoo 20.0 documentation and model sources.

Open the relevant pages and save dated findings in `evidence/vendor-docs.md` before planning live work. Record the installed or planned modules, any tenant-specific differences, and the import or configuration route you verified.

## Source-system documentation

Check the source vendor's official export, API and configuration guides for this edition and location. Record the supported route and the coverage gaps before normalizing the inputs.


## Catalog, menus and data transfer

Which exports include the active and archived catalog, menu positions and price modes? Which fields and import methods are exposed by the target?

- [Odoo · Import and export data](https://www.odoo.com/documentation/20.0/applications/general/export_import_data.html)
- [Odoo · External JSON-2 API](https://www.odoo.com/documentation/20.0/developer/reference/external_api.html)

## Restaurant register and service

Which devices use each register and menu? How do dine-in, takeaway, shared orders and preparation work on the intended register?

- [Odoo · Restaurant features](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
- [Odoo · Product attributes and variant creation](https://www.odoo.com/documentation/20.0/applications/sales/sales/products_prices/products/variants.html)

## Floor plans and tables

Which floor, label, capacity, shape and layout values can be extracted, imported or recreated in the editor?

- [Odoo · Floor plan editor](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#floor-plan-configuration)
- [Odoo · Odoo 20 floor and table models](https://github.com/odoo/odoo/blob/20.0/addons/pos_restaurant/models/pos_restaurant.py)

## Taxes and service profile mapping

Are source prices tax-inclusive? Which target taxes and fiscal positions handle each service profile and SKU exception?

- [Odoo · Taxes](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes.html)
- [Odoo · Fiscal positions](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes/fiscal_positions.html)

## Preparation, courses and displays

How are products routed to centers, and how do notes, courses and cancellations reach the kitchen?

- [Odoo · Preparation display](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/preparation.html)
- [Odoo · Kitchen printing and restaurant workflow](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#order-printing)

## Receipt, kitchen and bar printers

Which printer variant and transport are supported? How will receipt and preparation jobs, categories, and the drawer be assigned?

- [Odoo · Receipt printers, ePOS and local access](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/configuration/epos_printers.html)
- [Odoo · Kitchen printing](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#order-printing)

## Payment methods and terminals

What provider and model are approved, and what merchant provisioning, journal and register assignment are required?

- [Odoo · Payment terminal setup and providers](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/payment_methods/terminals.html)

## Table bookings and appointments

How are availability and capacity calculated, and what confirmation, cancellation and reminder messages should the guest see?

- [Odoo · Appointments](https://www.odoo.com/documentation/20.0/applications/productivity/appointments.html)
- [Odoo · Restaurant booking](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
- [Odoo · Email templates](https://www.odoo.com/documentation/20.0/applications/general/email_communication/email_template.html)
