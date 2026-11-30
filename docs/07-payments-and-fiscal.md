# Payment terminals and fiscal requirements

## Inventory and select the target integration

For each source payment method, record where staff use it, register/device assignments, whether it is manually settled or integrated, refund handling and the provider. Capture make, model, firmware, deployment and account ownership for an existing terminal. Check reuse with the acquiring provider. A terminal branded for one processor may require approved reboarding or replacement for another provider. Mobile Tap to Pay has its own device, OS, regional and merchant requirements.

Confirm the target country, company, currency, acquirer, merchant account and authorized deployment mode before provisioning. Configure the appropriate cash or manual methods with the accounting owner. Choose the provider integration by the actual target version and device. Use approved test/sandbox provisioning where it is available. [Odoo supported payment terminals](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/payment_methods/terminals.html)

Get provider confirmation for the specific terminal when considering standalone use after ending the source POS subscription or moving it to a new acquirer account. For Tap to Pay, identify the physical phone and its OS. Capture hardware quotes and commissioning lead times with their date and tax basis. [Equipment reuse and purchasing](../skills/lightspeed-to-odoo/references/site-handoff.md#decide-what-to-reuse-before-ordering)

## Configure the Odoo payment method

1. Under **Point of Sale → Configuration → Settings → Payment Terminals**, activate the approved integration for the target. Confirm the module and provider configuration guide before saving it.
2. In **Configuration → Payment Methods**, create or adopt the scoped method. Set the approved Bank journal for the integrated terminal, **Integration → Terminal**, the selected provider, and the intended register assignment. Verify which devices process which method after reload.
3. Provision and link the terminal in its provider environment. Put secrets in the designated provider or Odoo fields and keep them out of migration logs, screenshots, JSON and Git. Confirm the provider callback or registration steps from its current docs.
4. Verify the saved assignments remotely. Track activation, connectivity, webhook confirmation and actual terminal behavior as separate substeps in Materials. Treat a manual card fallback as a distinct method and settlement path. Confirm any apparent charge or settlement with the provider before retrying a failed or ambiguous transaction.

## Viva.com example

1. Check the actual outlet’s Viva merchant account and approved device. Confirm whether the chosen physical terminal or Viva.com Terminal app is supported by the merchant and Odoo. Pair the device in the provider portal using the approved activation flow and obtain the Terminal ID.
2. Obtain the credentials required by the target’s Viva setup. Odoo 20’s provider guide lists Merchant ID, API key, POS Client ID, POS Client Secret and Terminal ID. Use the correct merchant and environment for all values. Generating or rotating a credential may affect an existing integration, so coordinate with the account owner.
3. Enter the fields into the scoped Viva payment method in Odoo. Save and copy the generated Viva webhook endpoint directly into the provider portal. Select the transaction-created event confirmed in the current instructions and verify the callback registration. Store only a redacted confirmation in the run.
4. On the deployed register, complete only approved site tests. Compare the target’s transaction state with the provider result and confirm the intended refund path if part of the handoff. Keep the amount and evidence limited to the agreed test. Record unresolved terminal or callback behavior as waiting.

[Odoo 20 Viva setup (Spanish)](https://www.odoo.com/documentation/20.0/es_419/applications/sales/point_of_sale/payment_methods/terminals/viva_com.html) · [Viva POS credentials](https://developer.viva.com/getting-started/find-your-account-credentials/pos-apis-credentials/) · [Transaction Payment Created event](https://developer.viva.com/webhooks-for-payments/transaction-payment-created/)

## Fiscal equipment and reports

Identify what the venue actually uses and what is required for the site with its accounting owner and current official jurisdiction guidance. Record country localization, existing device and firmware, any signed receipt requirements, registration/activation state and the official supported Odoo pairing. Capture any live fiscal or payment dependencies before cutover. Verify separately that the required integration works with the version and installation. [Odoo fiscal localizations](https://www.odoo.com/documentation/20.0/applications/finance/fiscal_localizations.html)

Track confirmations rather than assumptions. The type of Odoo payment method, receipt printer and fiscal device are independent. An open fiscal prerequisite must remain visible in the dashboard even when the rest of the migration is complete.

For Belgium, select the `fiscal-belgium` documentation topic and verify the site’s exact certified POS release, FDM model and firmware along with the provider’s confirmation of the pairing. [Belgian SCE/GKS handoff](../skills/lightspeed-to-odoo/references/site-handoff.md#confirm-the-fiscal-pairing-where-applicable)
