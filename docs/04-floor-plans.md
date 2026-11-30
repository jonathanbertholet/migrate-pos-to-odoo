# Floor plans and tables

## Record the source layout

For every active floor, capture the display order, full floor name, table reference or label, seat count, shape, position and size. Record the coordinate origin, units, viewport and any decor, printed labels or background image. Include a screenshot of each full plan. If coordinates are measured from the editor rather than provided as stored values, record the reference dimensions and the measurement method. [Lightspeed floor plans](https://k-series-support.lightspeedhq.com/hc/en-us/articles/1260804656709-Creating-and-managing-floor-plans-and-tables)

Create `source/tables.csv` with `floor,table_name,seats,shape,x_px,y_px,width_px,height_px,lightspeed_table_reference`. Use a stable source table reference when exposed. Enter normalized geometry for the recorded origin and keep the original screenshot or export for comparison.

## Import or create the floor and table records

1. Open **Point of Sale → Configuration → Floor Plans** and inventory existing floors. Check their register associations and active orders before adopting or changing them. Odoo onboarding can create starter floors. Remove a starter floor from the active scope only after checking its orders, bookings and any other linked records.
2. Create or import the floor records before tables. Use the import plan if the model exposes a supported list. When needed, add the floor through the register’s floor editor, read back its External ID, and record the adoption in `mapping.floor_ids`. Keep the floor sequence consistent with the source.
3. Create or import tables with their floor, integer number and seat count. Use `table-crosswalk.csv` to verify the source identity and target number. Keep source number `0` if observed and accepted. Use a stable number for names such as `T1`. Preserve `table-numbers.json` across runs and document any numeric reassignment. [Odoo table model](https://github.com/odoo/odoo/blob/20.0/addons/pos_restaurant/models/pos_restaurant.py)
4. Assign the floors to the intended register under **Point of Sale → Configuration → Settings → Floors & Tables Map** or through the floor form. Check that active floors are in the intended order and that the register does not show unrelated starter floors.

## Match the visual layout

Open the target register, go to **Tables**, and use **Edit Floor Plan**. Select the actual floor, then set each table shape, dimensions, position and seats. Use the editor’s properties for resizing, rotation and colors. Apply the approved background, decor and labels from source evidence. Save each floor and reload it. [Odoo floor editor](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html#floor-plan-configuration)

Use a common scale and origin so the layout preserves spacing between groups. Allow a consistent top margin under the floor controls. Measure and compare representative alignments and the bounding box of each group at the target device size. When Odoo uses a numeric ID for a source lettered table, add the approved label with the floor editor and confirm the number shown by the selector, orders and receipts. Keep that difference visible in the crosswalk.

## Verify floors and bookings

- Compare per-floor table counts, seat totals, active assignments and stable table numbers with the CSV and the live register.
- Compare the saved screenshot to the source for shapes, spacing, relative placement and readability at counter and mobile sizes when both are in scope. If only a visual estimate is possible, record it with the screenshot and mark exact geometry as unverified.
- Where Booking is enabled, compare the corresponding Appointments resources against bookable tables, capacities, combined resources and the published guest flow. Verify that any table excluded from public booking remains usable for staff where intended. [Odoo restaurant booking](https://www.odoo.com/documentation/20.0/applications/sales/point_of_sale/restaurant.html)
