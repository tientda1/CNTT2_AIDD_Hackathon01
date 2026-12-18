# Actual HTTP results

70 checks passed. Full requests and responses: api-results.json.

| Check | Request | HTTP | Result |
|---|---|---|---|
| today unchanged | `GET /health` | 200 | {"today": "2026-12-21", "ok": true} |
| inclusive end date | `GET /rentals?date=2026-12-22` | 200 | IDs [1, 3, 6, 7] |
| combined filters | `GET /rentals?date=2026-12-22&status=PICKED_UP&category=CAMERA` | 200 | IDs [3] |
| lens filter | `GET /rentals?category=LENS` | 200 | IDs [4, 5, 6, 7, 8, 12, 14, 15, 17, 20] |
| invalid filter date=2026-13-01 | `GET /rentals?date=2026-13-01` | 400 | date is not a valid calendar date |
| invalid filter date=2026-02-30 | `GET /rentals?date=2026-02-30` | 400 | date is not a valid calendar date |
| invalid filter date=2026-2-01 | `GET /rentals?date=2026-2-01` | 400 | date must be a valid YYYY-MM-DD date |
| invalid filter category=OTHER | `GET /rentals?category=OTHER` | 400 | Invalid category filter |
| invalid filter status=OTHER | `GET /rentals?status=OTHER` | 400 | Invalid status filter |
| baseline report | `GET /reports/returns?from=2026-12-01&to=2026-12-20` | 200 | {"to": "2026-12-20", "from": "2026-12-01", "lateCount": 3, "latePercentage": 60, "revenue": 4280000, "returnedCount": 5} |
| report inclusive single day | `GET /reports/returns?from=2026-12-18&to=2026-12-18` | 200 | {"to": "2026-12-18", "from": "2026-12-18", "lateCount": 1, "latePercentage": 100, "revenue": 680000, "returnedCount": 1} |
| report empty | `GET /reports/returns?from=2027-01-01&to=2027-01-01` | 200 | {"to": "2027-01-01", "from": "2027-01-01", "lateCount": 0, "latePercentage": 0, "revenue": 0, "returnedCount": 0} |
| invalid report  | `GET /reports/returns` | 400 | from must be a valid YYYY-MM-DD date |
| invalid report ?from=2026-12-01 | `GET /reports/returns?from=2026-12-01` | 400 | to must be a valid YYYY-MM-DD date |
| invalid report ?from=2026-02-30&to=2026-12-21 | `GET /reports/returns?from=2026-02-30&to=2026-12-21` | 400 | from is not a valid calendar date |
| invalid report ?from=2026-12-22&to=2026-12-21 | `GET /reports/returns?from=2026-12-22&to=2026-12-21` | 400 | from must not be after to |
| pickup before period | `POST /rentals/2/pickup` | 409 | Pick-up is only allowed during the rental period |
| pickup active | `POST /rentals/3/pickup` | 409 | Only RESERVED rentals can be picked up |
| pickup missing | `POST /rentals/999999/pickup` | 404 | Rental not found |
| pickup success | `POST /rentals/1/pickup` | 200 | {"id": 1, "status": "PICKED_UP", "lateFee": 0, "refundAmount": 0, "extraCharge": 0} |
| pickup repeat | `POST /rentals/1/pickup` | 409 | Only RESERVED rentals can be picked up |
| invalid extension 2026-13-01 | `POST /rentals/1/extend` | 400 | newEndDate is not a valid calendar date |
| invalid extension 2026-02-30 | `POST /rentals/1/extend` | 400 | newEndDate is not a valid calendar date |
| invalid extension 2026-12-23 | `POST /rentals/1/extend` | 400 | An extension must add 1 to 7 days |
| invalid extension 2026-12-22 | `POST /rentals/1/extend` | 400 | An extension must add 1 to 7 days |
| invalid extension 2026-12-31 | `POST /rentals/1/extend` | 400 | An extension must add 1 to 7 days |
| invalid extension None | `POST /rentals/1/extend` | 400 | newEndDate must be a valid YYYY-MM-DD date |
| extend 3 days full price | `POST /rentals/1/extend` | 200 | fee=900000, history=1 |
| extend 4 days tiered | `POST /rentals/1/extend` | 200 | fee=1140000, history=2 |
| third extension rejected | `POST /rentals/1/extend` | 409 | Maximum extension limit (2) reached |
| seed count two rejected | `POST /rentals/9/extend` | 409 | Maximum extension limit (2) reached |
| extend invalid state or overdue 10 | `POST /rentals/10/extend` | 409 | Overdue rentals cannot be extended |
| extend invalid state or overdue 11 | `POST /rentals/11/extend` | 409 | Overdue rentals cannot be extended |
| extend invalid state or overdue 12 | `POST /rentals/12/extend` | 409 | Only active rentals can be extended |
| extend invalid state or overdue 13 | `POST /rentals/13/extend` | 409 | Only active rentals can be extended |
| extend missing | `POST /rentals/999999/extend` | 404 | Rental not found |
| conflict exactly last added day | `POST /rentals/4/extend` | 409 | Device is booked during the extra days |
| conflict next day | `POST /rentals/7/extend` | 409 | Device is booked during the extra days |
| cancelled rental does not block | `POST /rentals/6/extend` | 200 | fee=240000, history=1 |
| other reservation blocks | `POST /rentals/6/extend` | 409 | Device is booked during the extra days |
| history detail | `GET /rentals/1` | 200 | {"id": 1, "status": "PICKED_UP", "lateFee": 0, "refundAmount": 0, "extraCharge": 0} |
| invalid damage -1 | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage 1.5 | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage 100 | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage abc | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage None | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage True | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| invalid damage 2147483648 | `POST /rentals/3/return` | 400 | damageFee must be a nonnegative integer |
| return wrong state | `POST /rentals/2/return` | 409 | Only PICKED_UP rentals can be returned |
| return missing | `POST /rentals/999999/return` | 404 | Rental not found |
| early return no rental refund | `POST /rentals/3/return` | 200 | {"id": 3, "status": "RETURNED", "lateFee": 0, "refundAmount": 800000, "extraCharge": 0} |
| returned pickup rejected | `POST /rentals/3/pickup` | 409 | Only RESERVED rentals can be picked up |
| returned extension rejected | `POST /rentals/3/extend` | 409 | Only active rentals can be extended |
| returned return rejected | `POST /rentals/3/return` | 409 | Only PICKED_UP rentals can be returned |
| late two days | `POST /rentals/10/return` | 200 | {"id": 10, "status": "RETURNED", "lateFee": 300000, "refundAmount": 700000, "extraCharge": 0} |
| late five days damage excess | `POST /rentals/11/return` | 200 | {"id": 11, "status": "RETURNED", "lateFee": 1200000, "refundAmount": 0, "extraCharge": 150000} |
| varied data extension 1 | `POST /rentals/21/extend` | 200 | fee=101, history=1 |
| varied data extension 2 | `POST /rentals/22/extend` | 200 | fee=202, history=1 |
| varied data extension 5 | `POST /rentals/23/extend` | 200 | fee=465, history=1 |
| varied data extension 7 | `POST /rentals/24/extend` | 200 | fee=626, history=1 |
| return late boundary 2026-12-20 | `POST /rentals/25/return` | 200 | {"id": 25, "status": "RETURNED", "lateFee": 51, "refundAmount": 949, "extraCharge": 0} |
| return late boundary 2026-12-18 | `POST /rentals/26/return` | 200 | {"id": 26, "status": "RETURNED", "lateFee": 600000, "refundAmount": 1400000, "extraCharge": 0} |
| return late boundary 2026-12-15 | `POST /rentals/27/return` | 200 | {"id": 27, "status": "RETURNED", "lateFee": 120000, "refundAmount": 0, "extraCharge": 0} |
| return late boundary 2026-12-21 | `POST /rentals/28/return` | 200 | {"id": 28, "status": "RETURNED", "lateFee": 0, "refundAmount": 1000, "extraCharge": 0} |
| pickup after period | `POST /rentals/29/pickup` | 409 | Pick-up is only allowed during the rental period |
| create existing conflict | `POST /rentals` | 409 | Device is already rented in this period |
| create valid inclusive fees | `POST /rentals` | 201 | {"id": 30, "status": "RESERVED", "lateFee": 0, "refundAmount": 0, "extraCharge": 0} |
| create invalid date | `POST /rentals` | 400 | startDate is not a valid calendar date |
| create exceeds 14 days | `POST /rentals` | 400 | A rental lasts at most 14 days |
| create missing device | `POST /rentals` | 404 | Device not found |
