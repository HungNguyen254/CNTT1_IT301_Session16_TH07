"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        # Lưu: list (giờ, mã) + set mã để kiểm tra trùng nhanh O(1).
        self._rows = list(items)
        self._codes = {ma for _, ma in self._rows}

    def _sorted_rows(self):
        """Xếp cả lịch theo giờ tăng dần, cùng giờ mã nhỏ trước (Insertion sort tự cài, không dùng sort())."""
        rows = self._rows[:]
        for i in range(1, len(rows)):
            hen = rows[i]
            j = i - 1
            while j >= 0 and (rows[j][0], rows[j][1]) > (hen[0], hen[1]):
                rows[j + 1] = rows[j]
                j -= 1
            rows[j + 1] = hen
        return rows

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        ma = check_code(code)                       # kiểm tra mã trước
        if ma in self._codes:
            raise ValueError(f"Mã hẹn đã có: {ma}")
        gio = check_time(time_text)                 # rồi kiểm tra giờ
        # B1: thêm vào CUỐI lịch; B2: xếp lại CẢ lịch; B3: tìm vị trí mới
        self._rows.append((gio, ma))
        self._codes.add(ma)
        # nút thắt: O(n log n)-truyền-nhận nhưng tự cài là O(n^2)
        self._rows = self._sorted_rows()
        for i, (g, m) in enumerate(self._rows):
            if m == ma:
                return i + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._rows:
            raise ValueError("Không còn lịch hẹn")
        rows = self._sorted_rows()
        hen = rows[0]
        self._rows = rows[1:]
        self._codes.discard(hen[1])
        return hen

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return self._sorted_rows()


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        ma = check_code(code)
        if ma in self._codes:
            raise ValueError(f"Mã hẹn đã có: {ma}")
        gio = check_time(time_text)
        # Lịch luôn đã xếp: duyệt từ đầu tìm chỗ đầu tiên mà lịch hẹn mới đứng trước nó
        vi_tri = len(self._rows)
        for i, (g, m) in enumerate(self._rows):
            if (gio, ma) < (g, m):
                vi_tri = i
                break
        # chèn đúng chỗ, O(n) — không xếp lại cả lịch
        self._rows.insert(vi_tri, (gio, ma))
        self._codes.add(ma)
        return vi_tri + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    if which == "1":
        kind = ScheduleV1
    elif which == "2":
        kind = ScheduleV2
    else:
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    # snapshot() trả bản chép đã theo thứ tự khám → truyền thẳng làm items
    return kind(schedule.snapshot())


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    ket_qua = []
    for n in sizes:
        # Dựng dữ liệu trước, ngoài phần tính giờ
        rng = random.Random(7)
        du_lieu = [("VM%04d" % k, "%02d:%02d" %
                    (rng.randint(7, 16), rng.randint(0, 59))) for k in range(n)]
        dong = [n]
        for kind in (ScheduleV1, ScheduleV2):
            def lap(cls=kind, data=du_lieu):
                s = cls()
                for ma, gio in data:
                    s.add(ma, gio)
                return s
            ms = timeit.timeit(lap, number=1)
            dong.append(ms * 1000)
        ket_qua.append(tuple(dong))
    return ket_qua
