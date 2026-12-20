"""Sổ tài xế Xanh SM: đăng ký, đổi trạng thái, tra cứu, đếm tài xế sẵn sàng. Lưu bằng HashTable của nhóm."""

import re

_CODE_RE = re.compile(r"^TX\d{4,5}$")


class HashTable:
    """Có sẵn. Bảng băm chaining tự mở rộng (Session 13, Lesson 02, 03). Không sửa lớp này."""

    def __init__(self, capacity=8):
        self._capacity = capacity
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0

    def _index(self, key):
        """Có sẵn."""
        h = 0
        for ch in key:
            h = h * 31 + ord(ch)
        return h % self._capacity

    def put(self, key, value):
        """Có sẵn. Khóa đã có thì cập nhật; khóa mới thì thêm, vượt hệ số tải 0,75 thì gấp đôi số ô."""
        bucket = self._buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])
        self._size += 1
        if self.load_factor() > 0.75:
            self._resize()

    def get(self, key, default=None):
        """Có sẵn."""
        for pair in self._buckets[self._index(key)]:
            if pair[0] == key:
                return pair[1]
        return default

    def size(self):
        """Có sẵn."""
        return self._size

    def load_factor(self):
        """Có sẵn."""
        return self._size / self._capacity

    def _resize(self):
        """Có sẵn."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        for bucket in old_buckets:
            for pair in bucket:
                self._buckets[self._index(pair[0])].append(pair)


STATUSES = ("Sẵn sàng", "Đang chở khách", "Nghỉ")


def normalize(code):
    """Có sẵn. Mã chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Mã hợp lệ (đã chuẩn hóa): "TX" rồi 4 hoặc 5 chữ số."""
    norm_code = normalize(code)
    return _CODE_RE.fullmatch(norm_code) is not None


class DriverRegistry:
    def __init__(self):
        self._table = HashTable()   # mã tài xế -> [tên, trạng thái] (sửa tại chỗ, không cần put lại)
        self._available = 0         # bộ đếm O(1) số tài xế đang "Sẵn sàng"

    def register(self, code, name):
        """Đăng ký tài xế mới với trạng thái "Nghỉ"; trả dòng thông báo."""
        norm_code = normalize(code)
        if not is_valid_code(norm_code):
            return f"Mã không hợp lệ: {norm_code}"

        # O(1) trung bình: kiểm tra trùng trước khi chèn để giữ nguyên tên cũ
        if self._table.get(norm_code) is not None:
            return f"Mã đã tồn tại: {norm_code}"

        self._table.put(norm_code, [name, "Nghỉ"])
        return f"Đã đăng ký {norm_code}: {name}"

    def set_status(self, code, status):
        """Đổi trạng thái; cập nhật bộ đếm tài xế sẵn sàng; trả dòng thông báo."""
        if status not in STATUSES:
            return f"Trạng thái không hợp lệ: {status}"

        norm_code = normalize(code)
        record = self._table.get(norm_code)
        if record is None:
            return f"Không có tài xế {norm_code}"

        old_status = record[1]
        if old_status != status:
            # Cập nhật bộ đếm O(1) chỉ khi trạng thái thực sự đổi
            if old_status == "Sẵn sàng":
                self._available -= 1
            if status == "Sẵn sàng":
                self._available += 1
            record[1] = status

        return f"{norm_code}: {status}"

    def lookup(self, code):
        """Dòng thông tin tài xế "mã | tên | trạng thái", hoặc báo không có."""
        norm_code = normalize(code)
        record = self._table.get(norm_code)
        if record is None:
            return f"Không có tài xế {norm_code}"
        return f"{norm_code} | {record[0]} | {record[1]}"

    def count_available(self):
        """Số tài xế đang "Sẵn sàng", O(1)."""
        return self._available


if __name__ == "__main__":
    registry = DriverRegistry()
    print(registry.register("TX1001", "Nguyễn Văn An"))
    print(registry.register(" tx1002 ", "Trần Thị Bình"))
    print(registry.register("TX1001", "Lê Văn Cường"))
    print(registry.register("TX12a4", "Phạm Dũng"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("tx1002", "Sẵn sàng"))
    print(registry.set_status("TX1002", "Đang chở khách"))
    print(registry.set_status("TX1001", "Sẵn sàng"))
    print(registry.set_status("TX9999", "Nghỉ"))
    print(registry.set_status("TX1001", "Bay"))
    print(registry.lookup("tx1002"), "/", registry.lookup("TX7777"))
    print("Đang sẵn sàng:", registry.count_available())
