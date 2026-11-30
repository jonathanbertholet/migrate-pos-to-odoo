# Configure the restaurant POS

## Register and menu

1. Open **Point of Sale → Configuration → Settings** for the intended register. Enable restaurant mode where appropriate and choose the opening view. Confirm the company, journals, stock location if in scope, and whether the source’s counter and handheld devices need to work on the same table orders. If they should share orders, configure the intended shared register and verify assignments. Check any current open session before applying settings. [Odoo restaurant features](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
2. Compare the actual register menu with `menu-crosswalk.csv`. Confirm screen order, permitted categories, all saleable items, and visibility for archived and off-menu items. If separate preparation category tags are used, select only the actual menu categories as cashier-facing after checking the resulting products are still visible. Match custom tile captions and colors only where the native behavior can express them.
3. When products appear in several categories, compare each screen’s order against the source. Odoo uses a shared product order, so two incompatible source sequences need a deliberate decision. Treat menu duplicates, nested screens, product caption differences and native mobile presentation as individual comparisons. [Odoo POS product model](https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/models/product_template.py)

## Service presets, pricing and taxes

- Compare all used Lightspeed order profiles against Odoo **Configuration → Presets** and the register’s default. Check table orders and direct sales separately for the intended default preset, fiscal position, fulfillment settings and any service-specific note or price behavior. Include off-premises ordering in scope only where its actual rules are available.
- Confirm whether selling prices are tax-inclusive. Check tax definitions in Accounting and the destination rules and replacements shown by the Odoo build. Verify source and target treatment for drinks, food, tax exemptions and item exceptions as relevant. Record the actual External IDs used by the import. [Odoo taxes](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes.html) · [Fiscal positions](https://www.odoo.com/documentation/20.0/applications/finance/accounting/taxes/fiscal_positions.html)
- Use a controlled unpaid cart with representative SKUs from each materially different mapping. Compare unit price, applied tax, total and rounding with equivalent Lightspeed evidence. Record the selected preset and resolve unexpected tax or rounding before using the register for live sales.

## Modifiers, open prices and production

- Collect the parent item, list of choices, allowed combinations, default, optionality and surcharge for every affected item. Match with native attribute choices or combos when they affect what is sold. Use a preparation note when the instruction only changes kitchen handling. Preserve required choices and surcharge behavior and check the receipt and prep rendering for representative items.
- Review components and off-menu products so they do not appear as independent register tiles unless source staff sold them that way. Confirm how the register enters open prices and which employee roles can do so. Test the chosen price-entry flow before publishing those tiles. Keep any unresolved behavior in the dashboard’s `modifiers` task.
- Configure preparation routes, note templates, courses and a display if scoped. Compare assignment by SKU and test only the migrated behavior that matters, such as a cancellation that must update an existing ticket. See [Printers and preparation](06-printers-and-preparation.md).

## Staff, discounts, reservations and receipts

| Feature | Configure and read back |
| --- | --- |
| Employees and permissions | Active staff only, agreed roles and POS login type, and high-impact permissions for price overrides, refunds and tills. Avoid bringing PINs or raw credentials into the run folder. [Odoo multi-employee management](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/shop/multicashiers.html) |
| Discounts, tips and loyalty | Eligible products and registers, automatic versus manual trigger, expiry, redemption rules and limits. Move gift-card or wallet balances only with a reconciled ledger and owner-approved scope. [Odoo POS pricing](https://www.odoo.com/documentation/20.0/fr/applications/sales/point_of_sale/extra/pricing.html) · [Odoo gift cards and wallets](https://www.odoo.com/documentation/20.0/applications/sales/sales/products_prices/ewallets_giftcards.html) |
| Receipts | Official business details, logo, language, header and footer, tax breakdown and timing. Preview the target and keep the physical print and cash-drawer check in Materials. |
| Reservations | Enable and link Booking if requested. Match timezone, hours and exclusions, lead time, duration, increments, capacities and eligible resources. Include optional dietary and remarks questions only as agreed. Compare public and staff booking flows separately. [Odoo Appointments](https://www.odoo.com/documentation/20.0/applications/productivity/appointments.html) |
| Guest messages | Check the booking form, confirmation screen, and confirmation, cancellation and reminder emails on the target. Use approved visual assets. Check that the logo appears once in the intended position, the contact details are correct, and variable fields render. Send a test only to an approved address. |
| QR ordering and payments | Match eligible service types and menus, customer payment options and preparation triggers if used. [Odoo self-ordering](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/self_order.html) |

Inspect relationships before archiving unused sample products, categories, attributes, floors or appointment resources. Keep a before readback of any adopted or archived record. Compare the active register and booking resources after cleanup.

Verify the staff calendar's default duration independently of the public booking type. The **Tables → Booking** calendar cell can preselect the table, and the end-time picker has its own **Apply** action. Also check how the combined staff notes and the separate guest questions appear. Use the same evidence pass to review the intended header logo, the confirmation page and individual email templates. [Receipt and booking checks](../skills/lightspeed-to-odoo/references/operational-parity.md#check-receipts-bookings-and-messages)

If preparing representative margin evidence, compare a Lightspeed product-mix line with Odoo using the same quantity, tax-exclusive sales amount and total recorded cost. State the source report period and any unit or rounding assumptions. Use the money and costs actually recorded rather than an estimated recipe margin. [Odoo POS reporting model](https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/report/pos_order_report.py)
