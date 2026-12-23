"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    lich = make_schedule()                          # lịch mẫu 4 hẹn, bắt đầu với giải pháp 2
    while True:
        show_menu()
        lua_chon = input("Chọn chức năng (1-6): ").strip()
        if lua_chon == "1":                         # Xem lịch hẹn
            for i, (gio, ma) in enumerate(lich.snapshot(), 1):
                print(f"{i}. {gio} | {ma}")
        elif lua_chon == "2":                       # Thêm lịch hẹn
            try:
                ma = input("Mã hẹn: ")
                gio = input("Giờ khám (HH:MM): ")
                vi_tri = lich.add(ma, gio)
                print(f"Đã thêm, đứng thứ {vi_tri} trong lịch")
            except ValueError as loi:
                print("Lỗi:", loi)
        elif lua_chon == "3":                       # Gọi bệnh nhân tiếp theo
            try:
                gio, ma = lich.pop_next()
                print(f"Mời bệnh nhân {ma} (hẹn {gio})")
            except ValueError as loi:
                print("Lỗi:", loi)
        elif lua_chon == "4":                       # Chọn giải pháp
            print("1. Giải pháp 1 (thêm vào cuối rồi xếp lại)")
            print("2. Giải pháp 2 (chèn đúng chỗ)")
            phu = input("Chọn giải pháp (1-2): ").strip()
            try:
                lich = switch(lich, phu)
                print(f"Đang dùng giải pháp {phu}")
            except ValueError as loi:
                print("Lỗi:", loi)
        elif lua_chon == "5":                       # Đo so sánh hai giải pháp
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, t1, t2 in benchmark((100, 200, 400)):
                print(f"{n} | {t1:.1f} | {t2:.1f}")
        elif lua_chon == "6":                       # Thoát
            print("Tạm biệt!")
            break
        else:                                       # Menu chính sai
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
