# Translate Vietnamese

Quên bật bộ gõ tiếng Việt, gõ ra một đống chữ kiểu:

```
bor vofng owr casi refn ddi nhes
```

Chỉ cần **Ctrl+A** (hoặc bôi đen) rồi nhấn **Ctrl+Shift+Space**, app tự chuyển thành:

```
bỏ vòng ở cái rèn đi nhé
```

Không phải gõ lại. App chạy ngầm ở khay hệ thống và dùng được ở mọi chỗ gõ chữ trên Windows.

## Cài đặt

Tải file `Translate_Vietnamese_Setup_vX.Y.Z.exe` ở trang [Releases](https://github.com/3DSixStudio/Translate-Vietnamese/releases), chạy và bấm Next → Install.

- Không cần Python, không cần quyền admin.
- Có tuỳ chọn tự chạy cùng Windows, shortcut ở Start Menu / Desktop.
- Gỡ cài đặt trong Windows Settings › Apps.

## Cập nhật

Mở app → **Thông tin & cập nhật → Kiểm tra cập nhật**. App tải bản Setup mới nhất trên GitHub Releases, cài ngầm rồi tự mở lại. Mặc định app cũng tự kiểm tra mỗi khi khởi động.

## Tính năng

- Telex kiểu tự do giống UniKey: `vietej` → việt, `thuongw` → thương, `nguoiwf` → người, `dduowcj` → được.
- Chỉ đổi những chữ ra đúng một âm tiết tiếng Việt, nên từ tiếng Anh, link, email và chữ đã có dấu được giữ nguyên.
- Đổi phím tắt tuỳ ý, kể cả một phím đơn như F8 hoặc Pause.
- Chọn kiểu đặt dấu cũ (hòa, thủy) hoặc mới (hoà, thuỷ).
- Danh sách từ luôn giữ nguyên, ví dụ tên riêng (`Hari` sẽ không thành `Hải`).
- Giữ lại nội dung clipboard cũ sau khi chuyển.
- Ô "Thử ngay" trong app, và mục "Chuyển nội dung trong clipboard" ở menu khay.

> Lưu ý: Windows không cho app thường gửi phím vào cửa sổ đang chạy bằng quyền Administrator. Với những cửa sổ đó, hãy dùng mục "Chuyển nội dung trong clipboard" ở menu khay.

## Phát hành bản mới (dành cho người làm app)

1. Sửa code, tăng số trong `version.txt` (vd `1.0.1`) và viết `release_notes.md`.
2. Push lên `main`. GitHub Actions tự chạy test, build `TranslateVietnamese.exe`, đóng gói Setup bằng Inno Setup rồi tạo Release `v1.0.1`.
3. Người dùng bấm Kiểm tra cập nhật trong app là lên bản mới.

## Chạy từ source

```
pip install -r requirements.txt
python translate_vietnamese_app.py
```

Chạy test bộ chuyển: `python -m unittest discover tests`

---
Người làm app: **Hari** · 3DSixStudio
