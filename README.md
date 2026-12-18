# LensHub rental

Ứng dụng quản lý thuê máy ảnh và ống kính: Java 17, Spring Boot 3, MySQL và React/Vite. Đã bổ sung lọc loại, nhận máy, gia hạn và lịch sử, trả máy/quyết toán, báo cáo trả máy.

## Chạy trên Windows

1. Điền tài khoản MySQL trong `lenshub-rental/.env`, giữ `LENSHUB_TODAY=2026-12-21`.
2. Với database mới: chạy `database/init.sql` bằng MySQL client. **Tệp này xóa database lenshub_db cũ**; không chạy trên dữ liệu cần giữ. Lịch sử gia hạn tự tạo bởi Hibernate khi backend khởi động; có thể dùng `database/extension_logs.sql` để tạo tường minh.
3. Trong `lenshub-rental/backend`: `./gradlew.bat bootRun`.
4. Trong `lenshub-rental/frontend`: `npm ci`, rồi `npm run dev`.
5. Mở http://localhost:5173. API health tại http://localhost:8080/api/health.

Build: `./gradlew.bat test bootJar` trong backend; `npm run build` trong frontend.

### Cấu hình hiện tại trên máy này

Máy kiểm thử dùng MySQL 8.0.45 riêng ở `127.0.0.1:3308`, với mật khẩu lưu trong `.env`. Tiện ích bật instance này đã được giữ ngoài repository tại `%USERPROFILE%/.codex/lenshub-mysql8/start-local-mysql.ps1`. Sau khi khởi động lại Windows, có thể bật bằng PowerShell:

```powershell
& "$env:USERPROFILE/.codex/lenshub-mysql8/start-local-mysql.ps1"
```

Trên máy khác, dùng MySQL 8 của bạn và cấu hình `.env` tương ứng.

Backend hiện chạy với `lenshub_db` chứa 6 thiết bị và 20 đơn gốc. Các phép thử đã thay đổi dữ liệu trong database kiểm thử riêng, không ảnh hưởng bộ mẫu đang hiển thị.

## Tài liệu

- `AGENTS.md`: quy ước dự án.
- `docs/specification.md`: nghiệp vụ, trường hợp biên, quyết định trả sớm và phạm vi.
- `docs/plan.md`: kế hoạch từng bước và cách kiểm.
- `submission.md`: phản biện và bằng chứng kiểm thử thực tế.

## Kiểm thử với dữ liệu riêng

Cần Python và `python -m pip install pymysql`. Từ thư mục gốc chạy `python scripts/prepare_verification.py`: script tạo file tên database `docs/evidence/database.json` cục bộ (được bỏ qua bởi Git) và database tên mới `lenshub_verify_<timestamp>` từ dữ liệu mẫu, bỏ hoàn toàn lệnh DROP và không sửa database chính. Cần quyền CREATE DATABASE.

Để backend dùng database kiểm thử, trong PowerShell ở `lenshub-rental/backend`:

```powershell
$verification = Get-Content ../../docs/evidence/database.json | ConvertFrom-Json
$env:DB_URL = "jdbc:mysql://127.0.0.1:3308/$($verification.database)?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC"
./gradlew.bat bootRun
```

Trong terminal khác từ thư mục gốc: `python scripts/verify_api.py`, sau đó `python scripts/verify_audit.py` để chạy thêm kiểm tra đồng thời và trường hợp biên. Script xác nhận một thiết bị nonce từ MySQL xuất hiện qua HTTP trước khi thay đổi đơn, nhằm chặn kiểm thử nhầm database. Chỉ chạy với backend đang kết nối database kiểm thử mới tạo. Script thay đổi dữ liệu kiểm thử và ghi phản hồi HTTP thực tế; không chạy lại trên cùng dữ liệu đã biến đổi. Kết thúc kiểm thử, mở terminal mới để chạy backend bình thường bằng `.env`.

Lệnh trên dùng cổng 3308 trên máy hiện tại; khi dùng MySQL khác, điều chỉnh host/cổng cho khớp `.env`.

Repository: https://github.com/tientda1/CNTT2_AIDD_Hackathon01.

Đã bổ sung Git/GitHub theo yêu cầu tiếp theo. Commit đầu nhập nguyên bản ZIP starter (loại .env), sau đó tách tài liệu/backend/frontend/bằng chứng thành các commit riêng. Lịch sử được tạo sau khi triển khai, không backdate. Xem `docs/exam-audit.md` và phần Git trong `submission.md`. Họ tên người nộp cần tự điền.


## Bằng chứng nộp bài

Giữ toàn bộ request/response của 91 ca HTTP, log kiểm thử gộp, trích bằng chứng UI, lịch sử MySQL/restart, log build và bằng chứng Git trong `docs/evidence/`. Ảnh/snapshot toàn trang và các bản tổng hợp trùng lặp đã được bỏ; không cần chúng để chạy ứng dụng hoặc tái hiện kiểm thử.
