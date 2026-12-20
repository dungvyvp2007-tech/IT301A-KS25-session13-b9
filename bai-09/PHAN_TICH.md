# PHÂN TÍCH & THIẾT KẾ — SỔ TÀI XẾ (`HashTable`)

## 1. Phân tích Input / Output

| Hàm / Phương thức | Đầu vào (kiểu) | Đầu ra trường hợp thường | Đầu ra khi gặp bẫy (Edge Cases) |
| :--- | :--- | :--- | :--- |
| `normalize(code)` | `str` (có thể có khoảng trắng, chữ thường) | `str` đã `strip()` và `upper()` | Chuỗi rỗng `""` / sai kiểu -> `""` (không lỗi) |
| `is_valid_code(code)` | `str` | `bool` (`True` nếu khớp `TX` + 4–5 chữ số) | Bẫy 3 (`""`, `"TX"`, `"TX123"`, `"TX123456"`, `"TX12a4"`, `"AB1234"`) -> `False` |
| `register(code, name)` | `code: str`, `name: str` | `str`: `"Đã đăng ký TX1001: Nguyễn Văn An"` | Bẫy 1: chuẩn hóa mã trước khi in<br>Bẫy 2: `"Mã đã tồn tại: TX1001"` (giữ tên cũ)<br>Bẫy 3: `"Mã không hợp lệ: ..."` |
| `set_status(code, status)` | `code: str`, `status: str` | `str`: `"TX1001: Sẵn sàng"` | Trạng thái sai: `"Trạng thái không hợp lệ: Bay"`<br>Không có mã: `"Không có tài xế TX9999"`<br>Bẫy 4: không đổi bộ đếm khi từ chối hoặc đặt trùng `"Sẵn sàng"` |
| `lookup(code)` | `code: str` | `str`: `"TX1002 \| Trần Thị Bình \| Đang chở khách"` | Bẫy 1: tra theo mã chuẩn hóa<br>Không có mã: `"Không có tài xế TX7777"` |
| `count_available()` | Không có | `int`: số tài xế đang `"Sẵn sàng"` | Bẫy 4 & 5: luôn trả về `self._available_count` trong O(1) |

## 2. Thiết kế giải pháp

### Giá trị lưu trong `HashTable`
Lưu một **đối tượng bản ghi có thể biến đổi (mutable record)** — `DriverRecord(code, name, status)` — ứng với khóa là mã đã chuẩn hóa (`"TX1001"`).

- **Lý do:** `set_status` chỉ cần sửa thuộc tính `record.status` tại chỗ (in-place) mà **không cần gọi lại `put`**, tránh băm lại, dò lại bucket hoặc kích hoạt `resize` dư thừa.
- **Không dùng `dict` / `set`:** Mọi lưu trữ sổ tài xế đi qua `HashTable`; tập trạng thái hợp lệ dùng `tuple` cố định.

### Minh họa một ô (bucket) của bảng sau khi đăng ký `TX1001`, `TX1002`

| Thành phần của ô (bucket) | Nội dung minh họa |
| :--- | :--- |
| **Key (đã chuẩn hóa)** | `"TX1001"` |
| **Value (`DriverRecord`)** | `DriverRecord(code="TX1001", name="Nguyễn Văn An", status="Nghỉ")` |
| **Liên kết (nếu chaining)** | `-> ("TX1002", DriverRecord(code="TX1002", name="Trần Thị Bình", status="Nghỉ"))` |

## 3. Chạy tay 6 lệnh `set_status` của kịch bản

Giả sử ban đầu `TX1001` và `TX1002` đều ở trạng thái `Nghỉ`, `available_count = 0`:

| STT | Lệnh `set_status` | Trạng thái `TX1001` | Trạng thái `TX1002` | `available_count` sau lệnh |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Nghỉ` | **1** |
| 2 | `set_status(" tx1002 ", "Sẵn sàng")` | `Sẵn sàng` | `Sẵn sàng` | **2** |
| 3 | `set_status("Tx1002", "Đang chở khách")` | `Sẵn sàng` | `Đang chở khách` | **1** |
| 4 | `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Đang chở khách` | **1** (không tăng lại) |
| 5 | `set_status("TX9999", "Sẵn sàng")` | `Sẵn sàng` | `Đang chở khách` | **1** (bị từ chối) |
| 6 | `set_status("TX1001", "Bay")` | `Sẵn sàng` | `Đang chở khách` | **1** (bị từ chối) |

## 4. Vì sao `count_available()` không được duyệt cả bảng?

- **Yêu cầu vận hành:** Màn hình điều phối gọi `count_available()` mỗi giây; duyệt bảng làm tăng độ trễ không cần thiết và có thể chạm ngưỡng SLA khi số tài xế lớn.
- **Chi phí nếu duyệt bảng:** Với $N = 100{,}000$ tài xế và bảng có $M$ ô (thường $M \ge N$, ví dụ $M \approx 131{,}072$–$262{,}144$ sau khi tự mở rộng), gọi 100.000 lần sẽ tốn:
  - Tối thiểu $100{,}000 \times N = 10^{10}$ phép so sánh (nếu chỉ duyệt phần tử).
  - Thực tế $100{,}000 \times M \approx 1.3 \times 10^{10}$ đến $2.6 \times 10^{10}$ phép kiểm tra ô — vượt xa ngân sách 3 giây.
- **Giải pháp:** Duy trì biến `self._available_count` và cập nhật gia/giảm theo chuyển dịch trạng thái trong `set_status`.

## 5. Kiểm tra mã tồn tại trong `register` & lý do chuẩn hóa trước

- **Cách kiểm tra O(1) trung bình:** Gọi `table.get(norm_code)` (hoặc `contains`) trên `HashTable` đã chuẩn hóa hệ số tải (load factor) nhờ tự mở rộng.
- **Vì sao phải chuẩn hóa trước:** Đảm bảo `" tx1002 "`, `"Tx1002"`, `"TX1002"` cùng ánh xạ về một khóa duy nhất, ngăn đăng ký trùng lệch kiểu chữ/khoảng trắng và thống nhất mã in ra trong thông báo.

## 6. Bộ dữ liệu thử (6 đầu vào phủ đủ 5 bẫy)

| # | Bẫy phủ | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
| :---: | :---: | :--- | :--- | :--- |
| 1 | Bẫy 1 & 2 | `register(" tx1002 ", "Người Khác")` (sau khi có `TX1002`) | `Mã đã tồn tại: TX1002` | Khớp |
| 2 | Bẫy 1 | `lookup("Tx1002")` | `TX1002 \| Trần Thị Bình \| Đang chở khách` | Khớp |
| 3 | Bẫy 3 | `register("TX12a4", "Test")` | `Mã không hợp lệ: TX12A4` | Khớp |
| 4 | Bẫy 3 | `register("", "Test")` | `Mã không hợp lệ: ` | Khớp |
| 5 | Bẫy 4 | `set_status("TX1001", "Sẵn sàng")` (lần 2 liên tiếp) | `TX1001: Sẵn sàng`, `count_available()` giữ nguyên | Khớp |
| 6 | Bẫy 5 | 100.000 `register` + 50.000 đổi trạng thái + 100.000 `count_available()` | Hoàn tất `< 3s`, đếm chính xác | Khớp |

## 7. Độ phức tạp

| Hàm / Phương thức | Thời gian (Trung bình) | Thời gian (Xấu nhất) | Bộ nhớ phụ | Lý do |
| :--- | :---: | :---: | :---: | :--- |
| `normalize` | $O(L)$ | $O(L)$ | $O(L)$ | $L$ là độ dài chuỗi mã (rất nhỏ, ~5–10 ký tự) |
| `is_valid_code` | $O(1)$ | $O(1)$ | $O(1)$ | Chuẩn hóa + khớp mẫu độ dài cố định `TX` + 4–5 số |
| `register` | $O(1)$ | $O(N)$ | $O(1)$ | Tra cứu + chèn `HashTable` (amortized $O(1)$ khi resize) |
| `set_status` | $O(1)$ | $O(N)$ | $O(1)$ | Kiểm tra trạng thái, `get`, sửa `status` tại chỗ, cập nhật bộ đếm |
| `lookup` | $O(1)$ | $O(N)$ | $O(1)$ | Một lần tra cứu `HashTable` theo khóa chuẩn hóa |
| `count_available` | $O(1)$ | $O(1)$ | $O(1)$ | Trả về trực tiếp thuộc tính `_available_count` |
