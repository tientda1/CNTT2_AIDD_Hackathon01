# LensHub specification

## Scope
Implement exam sections 4.1–4.5, including documentation, runtime evidence, build and Git/GitHub handoff (authorized in the follow-up request). Exclude authentication, device CRUD and deployment. Existing creation, inclusive overlap detection and status filtering must continue working. TODAY stays 2026-12-21 from .env.

## API and rules
- GET /api/rentals?status=&category=&date=: ascending ID, combine filters; category CAMERA/LENS; inclusive startDate <= date <= endDate. Invalid supplied values return 400.
- POST /api/rentals/{id}/pickup: RESERVED only and TODAY in the inclusive period, otherwise 409; missing ID 404.
- POST /api/rentals/{id}/extend with {newEndDate}: active status, not overdue, fewer than 2 extensions. Strict real YYYY-MM-DD date, 1–7 additional days. Check overlap over [oldEndDate+1,newEndDate] against other active rentals, including another rental starting exactly on newEndDate. CANCELLED/RETURNED do not block. First 3 added days at full rate, remaining days at 80%; round total to nearest VND. Update count, fee and end date and insert history in one transaction.
- GET /api/rentals/{id}: {rental,history}, history ascending ID, survives restarts. Historical seed counters have no fabricated log entries.
- POST /api/rentals/{id}/return with optional {damageFee}: PICKED_UP only. Omitted damageFee is 0; supplied value must be a nonnegative JSON integer within database INT range. Invalid values return 400.
- Late days=max(0,TODAY-endDate). Late fee=round(min(lateDays,2)*rate*0.5+max(lateDays-2,0)*rate), capped at deposit. Refund=max(0,deposit-lateFee-damageFee), extra=max(0,lateFee+damageFee-deposit). Store fees, RETURNED and TODAY. Further pickup/extension returns 409.
- GET /api/reports/returns?from=&to=: both required real dates, from<=to. Only RETURNED with returnedDate in inclusive range. Count returns, count returnedDate>endDate, late percent rounded to nearest integer (0 for empty), sum rentalFee+extensionFee+lateFee+damageFee using long totals.
- Errors: {error}, 400 validation, 404 missing record, 409 invalid state/business rule. Bound money to stored INT fields rather than overflow.
- Serialize writes using a pessimistic device lock, with READ_COMMITTED transactions so waiting requests read the latest rental state and bookings. Concurrent creation/pickup/extension/return must preserve overlap rules, counters and history.

## Early return decision
Question: Does returning before endDate refund unused rental days?
Decision: Allow early return, keep rentalFee and extensionFee unchanged, no late fee; refund the deposit minus damageFee, charge excess damage separately. Do not change endDate.
Reason: The reserved period was committed to the customer; preserving agreed fees also keeps reporting consistent.
Check: sample #3 returned on 2026-12-21 before 2026-12-22 with no damage: rentalFee=1000000, lateFee=0, refundAmount=800000, extraCharge=0, status=RETURNED.

## Boundary verification
Check invalid calendar dates, inclusive end-day filters, pickup before/after period, absent IDs, all invalid states, extension 1/3/4/7/8 days, two-extension limit, overlap at new last day, cancelled overlap, overdue extension, noninteger/negative/string damage, 1/2/3+ late days, deposit cap, excess damages, early return, empty and invalid report intervals, persistent history and existing creation conflict.
