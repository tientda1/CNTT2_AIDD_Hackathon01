# Bằng chứng giao diện đã chạy

Trích gọn từ các snapshot Playwright và phản hồi HTTP đã ghi ngày 2026-12-18. Chỉ lược bỏ bảng danh sách lặp lại; không chạy mới hoặc thay đổi kết quả kiểm thử. Lượt thao tác đầy đủ dùng MySQL 26.7; lượt kiểm tra lịch sử sau đó dùng MySQL 8.0.45.

## Tạo đơn

```yaml
  - status [ref=f1e407]: "Đã tạo đơn #31"
```

## Nhận máy

```yaml
  - status [ref=f1e407]: "Đã cập nhật đơn #31"
    - 'heading "Chi tiết đơn #31 · Đang thuê" [level=3] [ref=f1e428]'
    - paragraph [ref=f1e429]: UI verification · Fujifilm X-T5 · 2026-12-21 → 2026-12-22
```

## Gia hạn

```yaml
  - status [ref=f1e407]: "Đã cập nhật đơn #31 · Phí gia hạn: 750.000 VND"
    - 'heading "Chi tiết đơn #31 · Đang thuê" [level=3] [ref=f1e428]'
    - paragraph [ref=f1e429]: UI verification · Fujifilm X-T5 · 2026-12-21 → 2026-12-25
```

## Quyết toán trả máy và lịch sử đã lưu

Phản hồi HTTP của đơn #31 sau thao tác trả máy trên UI:

```json
{
  "history": [
    {
      "id": 8,
      "rentalId": 31,
      "oldEndDate": "2026-12-22",
      "newEndDate": "2026-12-25",
      "addedDays": 3,
      "fee": 750000,
      "createdAt": "2026-12-21"
    }
  ],
  "rental": {
    "id": 31,
    "device": {
      "id": 3,
      "name": "Fujifilm X-T5",
      "category": "CAMERA",
      "dailyRate": 250000,
      "deposit": 800000
    },
    "customerName": "UI verification",
    "startDate": "2026-12-21",
    "endDate": "2026-12-25",
    "rentalFee": 500000,
    "deposit": 800000,
    "status": "RETURNED",
    "extensionCount": 1,
    "extensionFee": 750000,
    "lateFee": 0,
    "damageFee": 50000,
    "refundAmount": 750000,
    "extraCharge": 0,
    "returnedDate": "2026-12-21"
  }
}
```

Báo cáo UI sau toàn bộ lượt thử (bao gồm các fixture):

```yaml
    - generic [ref=f1e565]:
      - paragraph [ref=f1e566]:
        - text: "Đã trả:"
        - strong [ref=f1e567]: 13 đơn
      - paragraph [ref=f1e568]:
        - text: "Trả trễ:"
        - strong [ref=f1e569]: 8 đơn
      - paragraph [ref=f1e570]:
        - text: "Tỷ lệ trễ:"
        - strong [ref=f1e571]: 62%
      - paragraph [ref=f1e572]:
        - text: "Doanh thu:"
        - strong [ref=f1e573]: 12.300.253 VND
```

## Lịch sử sau đóng/mở lại trình duyệt

```yaml
    - 'heading "Chi tiết đơn #31 · Đã trả" [level=3] [ref=e419]'
    - heading "Lịch sử gia hạn" [level=4] [ref=e438]
    - table [ref=e440]:
      - rowgroup [ref=e441]:
        - row [ref=e442]:
          - columnheader "Ngày thực hiện" [ref=e443]
          - columnheader "Hạn cũ" [ref=e444]
          - columnheader "Hạn mới" [ref=e445]
          - columnheader "Thêm ngày" [ref=e446]
          - columnheader "Phí" [ref=e447]
      - rowgroup [ref=e448]:
        - row [ref=e449]:
          - cell "2026-12-21" [ref=e450]
          - cell "2026-12-22" [ref=e451]
          - cell "2026-12-25" [ref=e452]
          - cell "3" [ref=e453]
          - cell "750.000 VND" [ref=e454]
    - button "Đóng chi tiết" [ref=e455] [cursor=pointer]
```

## Lịch sử MySQL 8.0.45

```yaml
    - 'heading "Chi tiết đơn #1 · Đang thuê" [level=3] [ref=f3e419]'
    - heading "Lịch sử gia hạn" [level=4] [ref=f3e438]
    - table [ref=f3e440]:
      - rowgroup [ref=f3e441]:
        - row [ref=f3e442]:
          - columnheader "Ngày thực hiện" [ref=f3e443]
          - columnheader "Hạn cũ" [ref=f3e444]
          - columnheader "Hạn mới" [ref=f3e445]
          - columnheader "Thêm ngày" [ref=f3e446]
          - columnheader "Phí" [ref=f3e447]
      - rowgroup [ref=f3e448]:
        - row [ref=f3e449]:
          - cell "2026-12-21" [ref=f3e450]
          - cell "2026-12-23" [ref=f3e451]
          - cell "2026-12-26" [ref=f3e452]
          - cell "3" [ref=f3e453]
          - cell "900.000 VND" [ref=f3e454]
        - row [ref=f3e455]:
          - cell "2026-12-21" [ref=f3e456]
          - cell "2026-12-26" [ref=f3e457]
          - cell "2026-12-30" [ref=f3e458]
          - cell "4" [ref=f3e459]
          - cell "1.140.000 VND" [ref=f3e460]
    - button "Đóng chi tiết" [ref=f3e461] [cursor=pointer]
```

## Console phiên cuối cùng

```text
### Result
Total messages: 3 (Errors: 0, Warnings: 0)
Returning 0 messages for level "error"
```
