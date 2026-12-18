# Đối chiếu đề 02 sau kiểm tra lại

Ngày kiểm tra: 2026-12-18. Nguồn: PDF đề số 02 người dùng cung cấp, đối chiếu mã với commit starter `8e3bfae`. Đây là kết quả tự kiểm, không phải cam kết điểm của giảng viên.

## Sản phẩm

| Tiêu chí đề | Kết quả và bằng chứng |
|---|---|
| Lọc ngày gồm hai đầu, kết hợp trạng thái | Đạt; ca inclusive end date, combined filters trong api-results.json. |
| Ngày sai trả 400; loại CAMERA/LENS, loại sai 400 | Đạt; cả sai tháng, ngày không tồn tại, định dạng và loại sai được chạy thật. |
| Nhận máy đúng RESERVED, trong kỳ thuê | Đạt; thành công, trước kỳ, sau kỳ, sai trạng thái, thiếu ID đều có kiểm. |
| Ô chọn loại và nút nhận máy React | Đạt; Playwright; trích bằng chứng trong evidence/ui-evidence.md. |
| Gia hạn 1–7 ngày, ngày có thật/sau hạn cũ | Đạt; 1/2/3/4/5/7 ngày và các ca 0/âm/8 ngày, sai ngày, sai kiểu. |
| Phí gia hạn: 3 ngày đầu 100%, các ngày sau 80% | Đạt; kiểm giá 300000 và giá lẻ 101 để xác minh làm tròn tổng. |
| Trạng thái, quá hạn, tối đa 2 lần, thiếu ID | Đạt; 400/404/409 đúng; cả dữ liệu mẫu đã gia hạn 2 lần. |
| Chặn trùng lịch bao gồm ngày cuối, bỏ qua CANCELLED | Đạt; #4 gia hạn tới ngày #5 bắt đầu bị 409; #6 đi qua kỳ của #12 CANCELLED được phép. |
| Cập nhật đơn, phí lần này, lưu lịch sử MySQL, trả history | Đạt; kiểm HTTP, SQL trực tiếp và sau khởi động lại backend MySQL 8. |
| Nút gia hạn/xem lịch sử; tải lại vẫn còn | Đạt; luồng UI đầy đủ và trích kết quả sau tải lại và lịch sử trên MySQL 8 trong evidence/ui-evidence.md. |
| Trả chỉ PICKED_UP, thiếu ID, phí hư hỏng hợp lệ | Đạt; bỏ trống mặc định 0; số âm/lẻ/chuỗi/null/boolean/quá INT bị 400. |
| Phí trễ 1–2 ngày 50%, từ ngày 3 100%, trần cọc | Đạt; kiểm 1/2/3/5/6 ngày, ngày đúng hạn và giá ngày lẻ. |
| Hoàn cọc, thu thêm, lưu ngày trả/phí/trạng thái | Đạt; cả hoàn cọc và phí hư hỏng vượt cọc; không thao tác lại sau RETURNED. |
| Quy tắc trả sớm có câu hỏi, quyết định, lý do, ca kiểm | Đạt; mục Early return decision trong specification.md, kiểm API và UI giữ nguyên tiền thuê. |
| Báo cáo gồm hai đầu, số đơn/trễ/tỷ lệ/doanh thu | Đạt; báo cáo mẫu 5 đơn/3 trễ/60%/4280000đ, một ngày, rỗng; so tổng SQL độc lập sau các thao tác. |
| Báo cáo thiếu ngày/sai ngày/đảo khoảng trả 400 | Đạt; có đầu vào và phản hồi thật. |
| Tạo đơn/chặn trùng/lọc trạng thái cũ vẫn hoạt động | Đạt; hồi quy HTTP và UI; không viết cứng ID trong nghiệp vụ. |
| Build frontend, console không lỗi; backend gradlew/init gốc | Đạt; build logs, Console kiểm sau sửa CORS/favicon, backend Java 17 và init.sql gốc trên MySQL 8.0.45. |
| Không chỉ đúng dữ liệu mẫu | Có kiểm dữ liệu bổ sung với ID tự sinh, thiết bị mới, số tiền lẻ/tiền cọc khác; công thức và truy vấn không phụ thuộc ID mẫu. |

## Standards

Không phát hiện vi phạm cứng đối với quy ước dự án. Rà soát phát hiện hai rủi ro cần gia cố:

- Script HTTP có thể chạy nhầm backend database dù SQL dùng database thử. Đã thêm nonce SQL → xác nhận qua HTTP trước mọi HTTP mutation. Thử cố tình trỏ sai DB bị chặn, dữ liệu backend không đổi: `evidence/database-guard.json`.
- Transaction đơn thuần chưa ngăn yêu cầu đồng thời ghi đè phí/lịch sử. Đã khóa thiết bị và dùng READ_COMMITTED cho mutation; 4 cuộc đua tạo/nhận/gia hạn/trả được kiểm thật, số lần/phí/lịch sử và quyết toán nhất quán: `evidence/audit-results.json`.

Hai phát hiện đã được xử lý; không còn phát hiện nghiệp vụ chưa xử lý trong phạm vi kiểm tra này.

## Spec

Các nhóm 4.1–4.4 đạt trong phạm vi 91 ca HTTP, kiểm SQL và UI đã chạy. Đã khắc phục thiếu kiểm thử MySQL 8 và cập nhật tài liệu theo yêu cầu bổ sung Git. Phản biện sample-agent.diff giữ đúng 3 lỗi, có đoạn mã, ví dụ dữ liệu mẫu và cách sửa; file diff không bị thay đổi.

## Quy trình và bàn giao

- Có quy ước, đặc tả và kế hoạch được viết trước lúc triển khai trong phiên làm việc; các lần bổ sung phạm vi được ghi rõ.
- 70 ca chính + 21 ca bổ sung đạt trên MySQL 8.0.45, có toàn bộ request/status/response và lệnh chạy thật.
- Commit đầu: 36 tệp giống từng byte ZIP gốc, chỉ loại `.env` chứa cấu hình riêng; chứng cứ `evidence/original-baseline.json`.
- Có ít nhất 3 commit sau baseline, chia tài liệu/backend/frontend/kiểm thử. `submission.md` ghi log, diff --stat và status thực tế.
- Git được người dùng yêu cầu sau khi đã triển khai; lịch sử được nhập từ ZIP và chia theo nội dung vào thời điểm hiện tại, không backdate. Không thể chứng minh các commit đã tồn tại trong lúc triển khai trước đó. Việc chấm tiêu chí “commit theo tiến độ” phụ thuộc giảng viên.
- Repository theo tên được cung cấp: `tientda1/CNTT2_AIDD_Hackathon01`. Không đưa `.env`, build, node_modules hoặc dữ liệu MySQL lên GitHub.
- Người dùng chưa cung cấp họ tên; giữ ô cần tự điền. Lớp được ghi CNTT2 theo tên repository đã cung cấp. Việc nộp link lên hệ thống thi do người dùng thực hiện.
- Bài được thực hiện qua Codex trong phiên này; không tạo bằng chứng giả rằng đã thao tác bằng Antigravity IDE.

Chi tiết bằng chứng: [submission.md](../submission.md), [21 ca bổ sung](evidence/audit-results.json), [70 ca chính](evidence/api-results.json), [build frontend](evidence/frontend-build.txt), [build backend](evidence/backend-build.txt).

## Bản nộp sau dọn dẹp

Giữ phản hồi thô của 91 ca HTTP cùng script tái hiện; gộp log chạy và trích UI vào hai file `verification-run.txt`, `ui-evidence.md`. Giữ chứng cứ MySQL, restart, build và Git. Bỏ ảnh/snapshot toàn trang và các bản dữ liệu/tổng hợp trùng lặp. Không chạy lại hoặc sửa kết quả kiểm thử trong bước dọn dẹp.
