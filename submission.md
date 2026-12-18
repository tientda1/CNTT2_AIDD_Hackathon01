# PHIẾU NỘP BÀI – HACKATHON 01

- **Mã đề:** 02
- **Họ và tên:** (người nộp tự điền)
- **Lớp:** CNTT2
- **Link repository GitHub:** https://github.com/tientda1/CNTT2_AIDD_Hackathon01
- **Hệ điều hành:** Windows
- **Java:** backend thực chạy bằng Java 17.0.20.1 qua Gradle toolchain (Java mặc định máy: 21.0.13.1)
- **Node.js:** v26.8.1
- **MySQL dùng kiểm thử cuối:** 8.0.45, instance riêng 127.0.0.1:3308; lượt kiểm tra trước đó dùng MySQL 26.7

## 1. Tài liệu chuẩn bị trước khi triển khai

- [AGENTS.md](AGENTS.md): quy ước cụ thể về ngày, trạng thái, tiền, lỗi API, transaction và xác minh.
- [docs/specification.md](docs/specification.md): đặc tả, trường hợp biên, phạm vi không làm.
- [docs/plan.md](docs/plan.md): kế hoạch theo từng bước và cách kiểm.
- Quy tắc trả sớm tại mục **Early return decision** trong đặc tả: cho phép trả sớm, giữ nguyên tiền thuê/phí gia hạn, phí trễ 0, hoàn cọc sau khi trừ hư hỏng. Đã ghi câu hỏi, quyết định, lý do, ca kiểm và thực hiện đúng trên backend/UI.

## Môi trường và cách tái hiện bằng chứng

Đã chạy ngày 2026-12-18, giữ nguyên TODAY=2026-12-21. Do không có mật khẩu MySQL cũ, tạo instance MySQL riêng chỉ lắng nghe localhost:3308 (MySQL 8.0.45), mật khẩu ngẫu nhiên trong `.env`; không sửa instance 3306. Tiện ích bật MySQL riêng được giữ cục bộ ngoài repository, tại `%USERPROFILE%/.codex/lenshub-mysql8/start-local-mysql.ps1`; không thuộc các file nộp bài.

1. Chạy `python scripts/prepare_verification.py`: tạo database mới từ init.sql gốc, bỏ lệnh DROP.
2. Đặt DB_URL cho backend tới database mới (hướng dẫn trong README), chạy `./gradlew.bat bootRun` trong backend.
3. Chạy từ gốc: `python scripts/verify_api.py`.

Kết quả thực tế:

```text
Created isolated sample database: lenshub_verify_20261218_081330
ALL 70 REAL HTTP CHECKS PASSED; MySQL history verified.
```

Bộ thử bắt đầu từ 6 thiết bị/20 đơn gốc; sau đó tạo thêm fixture riêng (giá ngày 101đ để kiểm tra làm tròn và dữ liệu không viết cứng). Các kết quả dưới đây theo đúng thứ tự chạy; những đơn đã đổi trạng thái/ngày không được coi là dữ liệu gốc khi kiểm lại. Mỗi lần tái hiện phải tạo database kiểm thử mới. Backend hiện đã được chuyển về `lenshub_db` mới với 20 đơn gốc để dùng thử; database bằng chứng được giữ riêng.

Đầu vào, HTTP status và toàn bộ JSON trả về thực tế nằm tại [api-results.json](docs/evidence/api-results.json); log chạy được gộp tại [verification-run.txt](docs/evidence/verification-run.txt). Đây là HTTP tới Spring Boot và MySQL thật, không dùng mock.

## 2. Bằng chứng mục 4.1 – Lọc và nhận máy

| Ca kiểm | Đầu vào | HTTP | Kết quả thực tế |
|---|---|---|---|
| today unchanged | `GET /api/health` | 200 | {"today": "2026-12-21", "ok": true} |
| inclusive end date | `GET /api/rentals?date=2026-12-22` | 200 | IDs=[1, 3, 6, 7] |
| combined filters | `GET /api/rentals?date=2026-12-22&status=PICKED_UP&category=CAMERA` | 200 | IDs=[3] |
| lens filter | `GET /api/rentals?category=LENS` | 200 | IDs=[4, 5, 6, 7, 8, 12, 14, 15, 17, 20] |
| invalid filter date=2026-13-01 | `GET /api/rentals?date=2026-13-01` | 400 | date is not a valid calendar date |
| invalid filter date=2026-02-30 | `GET /api/rentals?date=2026-02-30` | 400 | date is not a valid calendar date |
| invalid filter date=2026-2-01 | `GET /api/rentals?date=2026-2-01` | 400 | date must be a valid YYYY-MM-DD date |
| invalid filter category=OTHER | `GET /api/rentals?category=OTHER` | 400 | Invalid category filter |
| invalid filter status=OTHER | `GET /api/rentals?status=OTHER` | 400 | Invalid status filter |
| pickup before period | `POST /api/rentals/2/pickup` | 409 | Pick-up is only allowed during the rental period |
| pickup active | `POST /api/rentals/3/pickup` | 409 | Only RESERVED rentals can be picked up |
| pickup missing | `POST /api/rentals/999999/pickup` | 404 | Rental not found |
| pickup success | `POST /api/rentals/1/pickup` | 200 | id=1; status=PICKED_UP; rentalFee=900000; extensionFee=0; lateFee=0; damageFee=0; refundAmount=0; extraCharge=0; returnedDate=None |
| pickup repeat | `POST /api/rentals/1/pickup` | 409 | Only RESERVED rentals can be picked up |
| pickup after period | `POST /api/rentals/29/pickup` | 409 | Pick-up is only allowed during the rental period |

## 3. Bằng chứng mục 4.2 – Gia hạn và lịch sử

| Ca kiểm | Đầu vào | HTTP | Kết quả thực tế |
|---|---|---|---|
| invalid extension 2026-13-01 | `POST /api/rentals/1/extend {"newEndDate": "2026-13-01"}` | 400 | newEndDate is not a valid calendar date |
| invalid extension 2026-02-30 | `POST /api/rentals/1/extend {"newEndDate": "2026-02-30"}` | 400 | newEndDate is not a valid calendar date |
| invalid extension 2026-12-23 | `POST /api/rentals/1/extend {"newEndDate": "2026-12-23"}` | 400 | An extension must add 1 to 7 days |
| invalid extension 2026-12-22 | `POST /api/rentals/1/extend {"newEndDate": "2026-12-22"}` | 400 | An extension must add 1 to 7 days |
| invalid extension 2026-12-31 | `POST /api/rentals/1/extend {"newEndDate": "2026-12-31"}` | 400 | An extension must add 1 to 7 days |
| invalid extension None | `POST /api/rentals/1/extend {"newEndDate": null}` | 400 | newEndDate must be a valid YYYY-MM-DD date |
| extend 3 days full price | `POST /api/rentals/1/extend {"newEndDate": "2026-12-26"}` | 200 | fee=900000; extensionFee=900000; history=1 |
| extend 4 days tiered | `POST /api/rentals/1/extend {"newEndDate": "2026-12-30"}` | 200 | fee=1140000; extensionFee=2040000; history=2 |
| third extension rejected | `POST /api/rentals/1/extend {"newEndDate": "2026-12-31"}` | 409 | Maximum extension limit (2) reached |
| seed count two rejected | `POST /api/rentals/9/extend {"newEndDate": "2026-12-30"}` | 409 | Maximum extension limit (2) reached |
| extend invalid state or overdue 10 | `POST /api/rentals/10/extend {"newEndDate": "2026-12-24"}` | 409 | Overdue rentals cannot be extended |
| extend invalid state or overdue 11 | `POST /api/rentals/11/extend {"newEndDate": "2026-12-24"}` | 409 | Overdue rentals cannot be extended |
| extend invalid state or overdue 12 | `POST /api/rentals/12/extend {"newEndDate": "2026-12-24"}` | 409 | Only active rentals can be extended |
| extend invalid state or overdue 13 | `POST /api/rentals/13/extend {"newEndDate": "2026-12-24"}` | 409 | Only active rentals can be extended |
| extend missing | `POST /api/rentals/999999/extend {"newEndDate": "2026-12-24"}` | 404 | Rental not found |
| conflict exactly last added day | `POST /api/rentals/4/extend {"newEndDate": "2026-12-28"}` | 409 | Device is booked during the extra days |
| conflict next day | `POST /api/rentals/7/extend {"newEndDate": "2026-12-24"}` | 409 | Device is booked during the extra days |
| cancelled rental does not block | `POST /api/rentals/6/extend {"newEndDate": "2026-12-24"}` | 200 | fee=240000; extensionFee=240000; history=1 |
| other reservation blocks | `POST /api/rentals/6/extend {"newEndDate": "2026-12-26"}` | 409 | Device is booked during the extra days |
| history detail | `GET /api/rentals/1` | 200 | id=1; status=PICKED_UP; rentalFee=900000; extensionFee=2040000; lateFee=0; damageFee=0; refundAmount=0; extraCharge=0; returnedDate=None; history=2 |
| varied data extension 1 | `POST /api/rentals/21/extend {"newEndDate": "2026-12-23"}` | 200 | fee=101; extensionFee=101; history=1 |
| varied data extension 2 | `POST /api/rentals/22/extend {"newEndDate": "2026-12-24"}` | 200 | fee=202; extensionFee=202; history=1 |
| varied data extension 5 | `POST /api/rentals/23/extend {"newEndDate": "2026-12-27"}` | 200 | fee=465; extensionFee=465; history=1 |
| varied data extension 7 | `POST /api/rentals/24/extend {"newEndDate": "2026-12-29"}` | 200 | fee=626; extensionFee=626; history=1 |

Lịch sử đã đọc trực tiếp trong MySQL: [mysql-history.json](docs/evidence/mysql-history.json). Sau khi dừng backend và chạy lại bằng gradlew, GET /api/rentals/1 vẫn có 2 bản ghi, extensionFee=2040000: [history-after-restart.json](docs/evidence/history-after-restart.json).

```text
History after backend restart: 2 entries, total extension fee 2040000 VND; PASS
```

## 4. Bằng chứng mục 4.3 – Trả máy và báo cáo

| Ca kiểm | Đầu vào | HTTP | Kết quả thực tế |
|---|---|---|---|
| baseline report | `GET /api/reports/returns?from=2026-12-01&to=2026-12-20` | 200 | {"revenue": 4280000, "latePercentage": 60, "lateCount": 3, "from": "2026-12-01", "to": "2026-12-20", "returnedCount": 5} |
| report inclusive single day | `GET /api/reports/returns?from=2026-12-18&to=2026-12-18` | 200 | {"revenue": 680000, "latePercentage": 100, "lateCount": 1, "from": "2026-12-18", "to": "2026-12-18", "returnedCount": 1} |
| report empty | `GET /api/reports/returns?from=2027-01-01&to=2027-01-01` | 200 | {"revenue": 0, "latePercentage": 0, "lateCount": 0, "from": "2027-01-01", "to": "2027-01-01", "returnedCount": 0} |
| invalid report  | `GET /api/reports/returns` | 400 | from must be a valid YYYY-MM-DD date |
| invalid report ?from=2026-12-01 | `GET /api/reports/returns?from=2026-12-01` | 400 | to must be a valid YYYY-MM-DD date |
| invalid report ?from=2026-02-30&to=2026-12-21 | `GET /api/reports/returns?from=2026-02-30&to=2026-12-21` | 400 | from is not a valid calendar date |
| invalid report ?from=2026-12-22&to=2026-12-21 | `GET /api/reports/returns?from=2026-12-22&to=2026-12-21` | 400 | from must not be after to |
| invalid damage -1 | `POST /api/rentals/3/return {"damageFee": -1}` | 400 | damageFee must be a nonnegative integer |
| invalid damage 1.5 | `POST /api/rentals/3/return {"damageFee": 1.5}` | 400 | damageFee must be a nonnegative integer |
| invalid damage 100 | `POST /api/rentals/3/return {"damageFee": "100"}` | 400 | damageFee must be a nonnegative integer |
| invalid damage abc | `POST /api/rentals/3/return {"damageFee": "abc"}` | 400 | damageFee must be a nonnegative integer |
| invalid damage None | `POST /api/rentals/3/return {"damageFee": null}` | 400 | damageFee must be a nonnegative integer |
| invalid damage True | `POST /api/rentals/3/return {"damageFee": true}` | 400 | damageFee must be a nonnegative integer |
| invalid damage 2147483648 | `POST /api/rentals/3/return {"damageFee": 2147483648}` | 400 | damageFee must be a nonnegative integer |
| return wrong state | `POST /api/rentals/2/return {}` | 409 | Only PICKED_UP rentals can be returned |
| return missing | `POST /api/rentals/999999/return {}` | 404 | Rental not found |
| early return no rental refund | `POST /api/rentals/3/return {}` | 200 | id=3; status=RETURNED; rentalFee=1000000; extensionFee=0; lateFee=0; damageFee=0; refundAmount=800000; extraCharge=0; returnedDate=2026-12-21 |
| returned pickup rejected | `POST /api/rentals/3/pickup` | 409 | Only RESERVED rentals can be picked up |
| returned extension rejected | `POST /api/rentals/3/extend {"newEndDate": "2026-12-24"}` | 409 | Only active rentals can be extended |
| returned return rejected | `POST /api/rentals/3/return {}` | 409 | Only PICKED_UP rentals can be returned |
| late two days | `POST /api/rentals/10/return {}` | 200 | id=10; status=RETURNED; rentalFee=1200000; extensionFee=0; lateFee=300000; damageFee=0; refundAmount=700000; extraCharge=0; returnedDate=2026-12-21 |
| late five days damage excess | `POST /api/rentals/11/return {"damageFee": 150000}` | 200 | id=11; status=RETURNED; rentalFee=1750000; extensionFee=0; lateFee=1200000; damageFee=150000; refundAmount=0; extraCharge=150000; returnedDate=2026-12-21 |
| return late boundary 2026-12-20 | `POST /api/rentals/25/return {}` | 200 | id=25; status=RETURNED; rentalFee=101; extensionFee=0; lateFee=51; damageFee=0; refundAmount=949; extraCharge=0; returnedDate=2026-12-21 |
| return late boundary 2026-12-18 | `POST /api/rentals/26/return {}` | 200 | id=26; status=RETURNED; rentalFee=300000; extensionFee=0; lateFee=600000; damageFee=0; refundAmount=1400000; extraCharge=0; returnedDate=2026-12-21 |
| return late boundary 2026-12-15 | `POST /api/rentals/27/return {}` | 200 | id=27; status=RETURNED; rentalFee=100000; extensionFee=0; lateFee=120000; damageFee=0; refundAmount=0; extraCharge=0; returnedDate=2026-12-21 |
| return late boundary 2026-12-21 | `POST /api/rentals/28/return {}` | 200 | id=28; status=RETURNED; rentalFee=101; extensionFee=0; lateFee=0; damageFee=0; refundAmount=1000; extraCharge=0; returnedDate=2026-12-21 |

### Kiểm chứng giao diện thực tế

Lượt kiểm thử giao diện ban đầu trên MySQL 26.7 đã dùng Playwright thao tác các bộ lọc và chạy trọn luồng trên http://127.0.0.1:5173:

1. Chọn Fujifilm X-T5, khách `UI verification`, từ 2026-12-21 đến 2026-12-22; tạo được đơn #31, rentalFee=500000, deposit=800000.
2. Bấm Nhận máy và Xác nhận: PICKED_UP.
3. Gia hạn tới 2026-12-25: thêm 3 ngày, fee=750000, lịch sử 1 bản ghi.
4. Trả máy với damageFee=50000: RETURNED, lateFee=0, refundAmount=750000, extraCharge=0. Tiền thuê 500000 và phí gia hạn 750000 được giữ nguyên khi trả sớm.
5. Báo cáo 2026-12-01..2026-12-21 sau toàn bộ kiểm thử: 13 đơn, 8 đơn trễ, 62%, doanh thu 12300253đ (có các fixture kiểm thử, khác báo cáo ban đầu 5 đơn/4280000đ).
6. Đóng và mở lại trình duyệt, xem lại chi tiết #31: trạng thái, quyết toán và lịch sử vẫn còn. GET xác nhận thêm CORS cho 127.0.0.1 được chấp nhận.

Bằng chứng đã gộp tại [ui-evidence.md](docs/evidence/ui-evidence.md): trích kết quả tạo/nhận/gia hạn, JSON quyết toán, báo cáo và lịch sử sau tải lại. Các snapshot toàn trang và ảnh kiểm tra trùng lặp đã được lược bỏ.

Khi kiểm tra trình duyệt đã phát hiện và sửa CORS chỉ cho phép localhost gây POST từ 127.0.0.1 trả 403, đồng thời bổ sung favicon để hết lỗi 404. Kiểm tra sau khi sửa, trong phiên trình duyệt mới:

```text
Total messages: 3 (Errors: 0, Warnings: 0)
Returning 0 messages for level "error"
```

## 5. Phản biện mã agent – đúng 3 lỗi trong sample-agent.diff

Không sửa hoặc áp dụng tệp sample-agent.diff.

| STT | Đoạn mã lỗi | Hậu quả với dữ liệu mẫu | Cách sửa đúng |
|---|---|---|---|
| 1 | `if (rental.getExtensionCount() > MAX_EXTENSION_COUNT)` | Đơn #9 đã có extensionCount=2 nhưng `2 > 2` sai, nên vẫn được gia hạn lần 3 tới 2026-12-30. | Dùng `>= MAX_EXTENSION_COUNT` trước khi cập nhật, trả 409 khi đã đủ 2 lần. |
| 2 | `other.getStartDate().isBefore(newEndDate) && other.getEndDate().isAfter(oldEndDate)` | Gia hạn #4 từ 2026-12-25 tới 2026-12-28 được cho qua dù #5 cùng thiết bị bắt đầu đúng 2026-12-28, giữ thiết bị ngày đó. | Kiểm tra giao nhau gồm hai đầu trên đoạn ngày thêm `[oldEndDate+1,newEndDate]`: `!addedStart.isAfter(other.endDate) && !other.startDate.isAfter(newEndDate)`. Chỉ xét đơn khác RESERVED/PICKED_UP. |
| 3 | Nhánh thêm trên 3 ngày: `(int) Math.round(dailyRate * 0.8 * addedDays)` | Gia hạn #1 thêm 5 ngày từ 2026-12-23 tới 2026-12-28, giá 300000đ: mã mẫu tính 1200000đ thay vì 1380000đ, thiếu 180000đ. | Phí = `min(days,3)*rate + max(days-3,0)*rate*0.8`, làm tròn tổng đến đồng; chỉ giảm giá cho các ngày từ thứ 4. |

## 6. Build, hồi quy và phạm vi sửa

### Chức năng tạo đơn có sẵn

| Ca kiểm | Đầu vào | HTTP | Kết quả thực tế |
|---|---|---|---|
| create existing conflict | `POST /api/rentals {"deviceId": 4, "customerName": "Conflict", "startDate": "2026-12-28", "endDate": "2026-12-29"}` | 409 | Device is already rented in this period |
| create valid inclusive fees | `POST /api/rentals {"deviceId": 4, "customerName": "New customer", "startDate": "2027-01-01", "endDate": "2027-01-02"}` | 201 | id=30; status=RESERVED; rentalFee=300000; extensionFee=0; lateFee=0; damageFee=0; refundAmount=0; extraCharge=0; returnedDate=None |
| create invalid date | `POST /api/rentals {"deviceId": 4, "customerName": "Invalid", "startDate": "2027-02-30", "endDate": "2027-03-01"}` | 400 | startDate is not a valid calendar date |
| create exceeds 14 days | `POST /api/rentals {"deviceId": 4, "customerName": "Invalid", "startDate": "2027-02-01", "endDate": "2027-02-15"}` | 400 | A rental lasts at most 14 days |
| create missing device | `POST /api/rentals {"deviceId": 999999, "customerName": "Invalid", "startDate": "2027-02-01", "endDate": "2027-02-02"}` | 404 | Device not found |

### Build chạy thực tế

Trong frontend đã chạy `npm ci` và `npm run build`. Kết quả build cuối: [frontend-build.txt](docs/evidence/frontend-build.txt).

```text
vite v5.4.21 building for production...
✓ 32 modules transformed.
✓ built in 322ms
```

Trong backend đã chạy `./gradlew.bat test bootJar`: [backend-build.txt](docs/evidence/backend-build.txt).

```text
> Task :bootJar
> Task :test NO-SOURCE
BUILD SUCCESSFUL in 1s
```

`test NO-SOURCE` nghĩa là chưa có test JUnit; bằng chứng nghiệp vụ là 70 ca HTTP tích hợp thật và kiểm tra UI ở trên. Backend cũng đã khởi động thành công bằng `./gradlew.bat bootRun` với Java 17.0.20.1, cả database kiểm thử và init.sql gốc.

Phạm vi thay đổi: service/controller xử lý nghiệp vụ và lỗi API, entity/repository/migration lịch sử gia hạn, CORS, giao diện/API client/favicon, tài liệu và script kiểm thử/khởi động MySQL riêng. Giữ nguyên dữ liệu trong init.sql, sample-agent.diff và LENSHUB_TODAY. `.env` chỉ chứa cấu hình cục bộ, được loại trừ cùng build/node_modules bằng .gitignore.

Phần Git/GitHub đã được bổ sung theo yêu cầu tiếp theo; xem mục 7 bên dưới. Họ tên người nộp chưa được cung cấp, cần tự điền.

Đã khắc phục giới hạn môi trường: toàn bộ 70 ca HTTP được chạy lại trên MySQL 8.0.45 và đạt; thêm 21 ca kiểm tra cũng đạt (tổng 91 HTTP checks), gồm 4 cuộc đua tạo/nhận/gia hạn/trả và kiểm tra báo cáo độc lập bằng SQL. Phép thử nhầm database bị chặn trước khi sửa đơn. Bằng chứng: [verification-run.txt](docs/evidence/verification-run.txt), [audit-results.json](docs/evidence/audit-results.json), [database-guard.json](docs/evidence/database-guard.json), [UI MySQL 8](docs/evidence/ui-evidence.md). Lịch sử sau restart cũng đã kiểm lại trên MySQL 8. `npm ci` báo 2 cảnh báo bảo mật trong bộ phụ thuộc Vite 5 của starter (1 moderate, 1 critical); chưa nâng major ngoài phạm vi đề.

## 7. Git và GitHub – bổ sung theo yêu cầu tiếp theo

Repository: https://github.com/tientda1/CNTT2_AIDD_Hackathon01

Commit đầu `8e3bfae` nhập 36 tệp giống từng byte với ZIP starter, loại `.env` chứa cấu hình riêng. Sau đó có các commit riêng cho quy ước/đặc tả/kế hoạch, backend, frontend và kiểm thử/bàn giao. Lịch sử được tạo sau triển khai theo yêu cầu bổ sung Git, không backdate; không thể coi đây là bằng chứng commit đã tồn tại trong quá trình triển khai trước đó.

Snapshot Git thực tế tại commit `7376dba` trước commit bổ sung bằng chứng Git này:

```text
$ git log --oneline
7376dba test: verify exam workflows on MySQL 8 and document runtime evidence
2c04e7a feat: connect rental actions, history and return reports in React
49cbcfb feat: implement rental workflows, settlement and persistent extension history
7a9e913 docs: define project rules, rental specification and verification plan
8e3bfae chore: import original exam 02 starter kit

$ git diff --stat 8e3bfae HEAD
 .gitattributes                                     |    4 +
 .gitignore                                         |    8 +
 AGENTS.md                                          |   12 +
 README.md                                          |   48 +
 docs/evidence/api-results.json                     | 1712 ++++++++++++++++++++
 docs/evidence/api-run.txt                          |   71 +
 docs/evidence/api-summary.md                       |   76 +
 docs/evidence/audit-results.json                   |  599 +++++++
 docs/evidence/audit-run.txt                        |    1 +
 docs/evidence/backend-build.txt                    |   18 +
 docs/evidence/browser-console.txt                  |    3 +
 docs/evidence/database-guard.json                  |    5 +
 docs/evidence/database.json                        |    1 +
 docs/evidence/final-smoke.json                     |  620 +++++++
 docs/evidence/frontend-build.txt                   |   13 +
 docs/evidence/history-after-restart.json           |   45 +
 docs/evidence/mysql-history.json                   |   16 +
 docs/evidence/original-baseline.json               |    7 +
 docs/evidence/ui-created.yml                       |   83 +
 docs/evidence/ui-extended.yml                      |  193 +++
 docs/evidence/ui-filter.yml                        |  134 ++
 docs/evidence/ui-final.yml                         |  299 ++++
 docs/evidence/ui-history-after-reload.yml          |  472 ++++++
 docs/evidence/ui-mysql8-history.yml                |  479 ++++++
 docs/evidence/ui-mysql8.yml                        |  428 +++++
 docs/evidence/ui-picked-up.yml                     |  179 ++
 docs/evidence/ui-reload.yml                        |  427 +++++
 docs/evidence/ui-rental-result.json                |   36 +
 docs/evidence/ui-return-report.yml                 |  193 +++
 docs/exam-audit.md                                 |   53 +
 docs/plan.md                                       |   11 +
 docs/specification.md                              |   24 +
 .../main/java/com/lenshub/config/CorsConfig.java   |    2 +-
 .../com/lenshub/controller/RentalController.java   |   19 +-
 .../com/lenshub/controller/ReportController.java   |   14 +
 .../lenshub/exception/GlobalExceptionHandler.java  |    4 +
 .../main/java/com/lenshub/model/ExtensionLog.java  |   37 +
 .../com/lenshub/repository/DeviceRepository.java   |    8 +
 .../lenshub/repository/ExtensionLogRepository.java |    7 +
 .../com/lenshub/repository/RentalRepository.java   |    5 +
 .../java/com/lenshub/service/RentalService.java    |  133 +-
 lenshub-rental/database/extension_logs.sql         |   13 +
 lenshub-rental/frontend/index.html                 |    1 +
 lenshub-rental/frontend/public/favicon.svg         |    1 +
 lenshub-rental/frontend/src/App.jsx                |  108 +-
 lenshub-rental/frontend/src/api/rentalsApi.js      |   16 +-
 lenshub-rental/frontend/src/styles.css             |    9 +
 output/playwright/lenshub-history.png              |  Bin 0 -> 257955 bytes
 output/playwright/lenshub-ready.png                |  Bin 0 -> 47770 bytes
 scripts/prepare_verification.py                    |   32 +
 scripts/start-local-mysql.ps1                      |   15 +
 scripts/verify_api.py                              |  130 ++
 scripts/verify_audit.py                            |   81 +
 submission.md                                      |  202 ++-
 54 files changed, 7041 insertions(+), 66 deletions(-)

$ git status
On branch main
nothing to commit, working tree clean
```

Nhận xét phạm vi: chỉ thay đổi backend nghiệp vụ/CORS, frontend, thêm bảng lịch sử, tài liệu, script và bằng chứng. Không sửa init.sql hoặc sample-agent.diff; không có .env, backend/build, .gradle, frontend/node_modules hay dist trong bất kỳ commit nào. Đã quét 92 blob Git và không có mật khẩu cục bộ. Bằng chứng [git-state.txt](docs/evidence/git-state.txt), [git-safety.json](docs/evidence/git-safety.json), [đối chiếu toàn bộ đề](docs/exam-audit.md).

Sau snapshot này chỉ có commit ghi lại chính các bằng chứng Git; trạng thái và đồng bộ GitHub được kiểm lại khi bàn giao.

## 8. Dọn bản nộp

Đã bỏ ảnh kiểm tra, snapshot giao diện toàn trang, bảng tổng hợp trùng với các ca trong phiếu này và JSON smoke chứa lại toàn bộ dữ liệu mẫu. Bằng chứng UI được trích nguyên nội dung cần thiết vào `docs/evidence/ui-evidence.md`; hai log kiểm thử được gộp vào `verification-run.txt`. Các request/status/response của 70 ca chính và 21 ca bổ sung, SQL lịch sử, lịch sử sau restart, build và Git vẫn được giữ nguyên.

Giữ ba script `prepare_verification.py`, `verify_api.py`, `verify_audit.py` để tái hiện kiểm thử. File `docs/evidence/database.json` do script tạo được giữ cục bộ và bỏ theo dõi Git; tiện ích bật MySQL riêng chuyển ra ngoài repository. Chỉ thay đổi cách lưu bằng chứng và tài liệu, không thay đổi mã nghiệp vụ hoặc kết quả kiểm thử đã ghi.
