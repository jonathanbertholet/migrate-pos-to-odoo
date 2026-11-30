# Printers, cash drawer and order preparation

## Build the routing and hardware inventory

For each physical printer, capture the exact label and model suffix, interface, firmware when relevant, supported paper size, current LAN address or IoT selection, and physical location. Identify its receipt station and preparation routes from source. A MAC address identifies hardware and may help find a DHCP lease. Get the printer’s actual address from its status slip or the router, then have the site reserve the address. Keep merchant identifiers and network topology inside the run’s access boundary. [Lightspeed printing](https://k-series-support.lightspeedhq.com/hc/en-us/articles/4403006478107-How-printing-works) · [Odoo receipt printers](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/configuration/epos_printers.html)

Build a route crosswalk before touching printers. Record center, printer, department or SKU coverage, course rules, per-item versus grouped printing, cancellation or transfer ticket behavior and when jobs are sent. Check a subset of representative products and exceptions from each department. Keep empty or unused source routes visible, including why there is no target assignment.

## Pick the transport

| Connection | When to use it | What to verify |
| --- | --- | --- |
| Network ePOS | A known supported network ePOS model, with access from the device actually running Odoo POS | Exact variant, interface, reserved IP, supported HTTP/LNA or certificate route, and connectivity from each intended register device |
| Odoo IoT | The model or attachment requires the supported bridge and the installation is provisioned for it | Bridge enrolled in the intended database, device discovered by that bridge, print device selected in Odoo, and network/firmware conditions |
| Another vendor method | The actual Odoo app and confirmed device have a documented integration | Target and vendor documentation, exact model, and successful check from the intended register |

For direct Epson LNA, follow the current Odoo model-specific setup, including printer-side HTTP mode, browser permission and a supported browser. For USB or ESC/POS devices that need IoT, pair the Odoo IoT system and verify detection before creating the printer record. A network ping or a successful test page from a different office does not prove the actual register can print. [Odoo ePOS setup and compatibility](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/configuration/epos_printers.html) · [Odoo IoT printer connection](https://www.odoo.com/documentation/20.0/applications/productivity/iot/devices/printer.html)

## Configure the target records

1. In **Point of Sale → Configuration → Settings → Connected Devices**, enable receipt printing for the intended register. Create or select a printer whose purpose is **Receipt**, choose the confirmed transport, supply its address or device, and set paper size and the relevant settings. Verify whether the business prints automatically, on demand, or needs additional copies.
2. Under **Preparation**, enable preparation printers. Create or select **Preparation** printer records and set their exact printed product categories. A supported device may receive separate logical records at one physical address for distinct duties. Check that categories are not inadvertently printed twice or omitted. Use prepare-only categories to separate routing from the customer-facing menu when needed. [Odoo order printing](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#order-printing)
3. Match preparation notes, courses and change handling, and configure kitchen or bar displays as scoped. Filter the display by the intended categories and registers, then view an unpaid example order and ensure it reaches the intended queue, including the relevant change or course. Clean up the test draft. [Odoo preparation display](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/preparation.html)
4. Confirm the drawer connection and cable against the supported hardware. Link the drawer through the receipt printer or bridge when supported. Record the source opening behavior and validate the intended target cash handling on-site. Record physical output separately from the saved link and route assignments.

## Resolve on-site dependencies

When the device is unavailable, record what can be checked remotely, such as model compatibility, target categories and rendering. Leave the missing model, address, pairing or actual output as an open substep under **Materials setup & requirements**. Confirm representative output for the migrated routes from the deployed devices. Examples include one kitchen and bar order, a cancellation or course ticket used by the venue, an accurate receipt, and a cash drawer event where authorized.

If a job does not print, confirm its route first, then check the saved printer type, address, permission and paper size. Compare a printer test page with a POS-generated job. Inspect network access from the same browser or IoT bridge used for the order. If Lightspeed prints on a transfer or bypasses courses per bar route and the target does not expose that behavior, record the observed difference and discuss it before applying a workaround.

Match the routing of every intended saleable SKU, including exemptions and unused production centers. Check the pending course, ticket change and cancellation cleanup when those behaviors matter at the site. [Preparation verification procedure](../skills/lightspeed-to-odoo/references/operational-parity.md#check-preparation-and-margin-against-the-source)
