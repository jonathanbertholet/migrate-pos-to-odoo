# Production and equipment handoff

## Confirm production access before booking the switch

Check whether the existing configured database is on a trial or paid subscription. Record the expiry if applicable, the production plan and apps in scope, and the owner or Odoo contact confirming activation of that database. Include any subscription or device lead time in the owner handoff. Preserve the target database identity used for imports and readbacks. Track this under `production-access`.

## Decide what to reuse before ordering

| Item | Evidence and owner decision |
| --- | --- |
| Counter register and handheld | Get the physical model, OS and browser, the device roles, the assigned POS register and the network used on site. Use the physical model alongside the nickname recorded by the source. For an Apple device, **Settings → General → About** shows the model name and OS version. Check the provider’s eligibility for mobile payments. |
| Printer and drawer | Get a printer status slip or router lease tied to the source printer’s MAC, the exact printer variant and LAN interface, roll width and power location. Record the printer’s address from that evidence and reserve it. Identify the drawer model and cable, and record cash-only opening, counting policy and opening float when those were part of the source setup. |
| Terminal | Confirm the owner and acquiring agreement for the actual unit before assuming compatibility. Ask the incumbent provider whether that unit can take standalone payments under the intended account after POS cancellation. A standalone route needs a matching manual Odoo payment method and reconciliation. For direct Adyen integration, ask the provider and acquirer whether the specific terminal can be transferred to the destination merchant and store. For Viva, confirm the model, OS, merchant activation and terminal ID for each intended device. |
| Optional bridge and display | Determine whether the printer or fiscal connection needs an approved local bridge. Record device and network reachability, and screen, power and mount if a separate kitchen display is in scope. |

[Odoo printer compatibility](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/configuration/epos_printers.html) · [Lightspeed standalone payments](https://k-series-support.lightspeedhq.com/hc/en-us/articles/5028210082715-Standalone-payments) · [Adyen terminal assignment](https://docs.adyen.com/point-of-sale/managing-terminals/assign-terminals/) · [Viva iPhone and OS requirements](https://euhelp.viva.com/en/articles/8176716-which-devices-and-operating-systems-can-use-tap-to-pay-on-iphone-and-accept-payments-through-viva-com-terminal)

For new equipment, give the owner compatible choices by use case, merchant country, payment type, portability and printer needs. Record the supplier link, quote date, tax basis, availability, support and lead time. Confirm device compatibility with the actual integration and intended account before purchase.

## Confirm the fiscal pairing where applicable

For a Belgian SCE/GKS migration, capture what the source reports for FDM registration and verify any legacy hardware from its label. Confirm the establishment’s applicable path with the owner and current authority guidance. Check the exact POS release and the FDM model, firmware and certificates in the current tables, then have the provider confirm that combination on the intended hosted database and any bridge. Record the production quote and the installation and registration owner. Track registration, pairing and approved fiscal receipt and reporting evidence as substeps. [SPF Finances SCE 2.0 guidance](https://www.systemedecaisseenregistreuse.be/fr/sce-20-0) · [Certified systems and FDMs](https://www.systemedecaisseenregistreuse.be/fr/systemes-certifies/sce-2-0)

## Handoff to the restaurant

Summarize what is configured, what was verified on the live register, what depends on production activation or site access, and which hardware or provider decisions the owner needs to make. Give each on-site item the device, missing value, responsible person and completion condition. Typical site work includes pairing the terminal and fiscal device, confirming receipt, kitchen and bar output and the drawer, and matching an authorized payment or refund to the provider result.

Arrange staff access and training with the owner. Keep routine teaching out of the migration verification tally. Ask for explicit scope before adding adjacent work, such as a staff attendance app or an electronic staff register. Confirm how the site picks the switch date, handles remaining open orders and operations and communicates the first production shift.
