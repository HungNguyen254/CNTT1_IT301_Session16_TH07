# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch | — | các dòng `1. 07:45 \| VM1002` theo thứ tự khám | — |
| 2. Thêm lịch hẹn | Mã (chuỗi), giờ HH:MM (chuỗi) | `Đã thêm, đứng thứ <k> trong lịch` | `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số` / `Lỗi: Mã hẹn đã có: <mã>` / `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi tiếp theo | — | `Mời bệnh nhân <mã> (hẹn <giờ>)` | Lịch trống → `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | "1" hoặc "2" | `Đang dùng giải pháp <i>` — lịch, mã đã dùng giữ nguyên | Khác → `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo | — | bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 100, 200, 400 | — |
| 6. Thoát | — | `Tạm biệt!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Quy tắc lịch: giờ tăng dần; cùng giờ thì mã nhỏ hơn trước (bẫy 1: VM1001 trước VM1004 ở 08:30).

## 2. Luồng chương trình

```text
lich = make_schedule()              # 4 lịch hẹn mẫu, bắt đầu giải pháp 2
lặp mãi:
    in menu chính; đọc lựa chọn
    1: snapshot() → in "i. giờ | mã"
    2: đọc mã, giờ → add → "Đã thêm, đứng thứ k trong lịch" / "Lỗi: ..."
    3: pop_next → "Mời bệnh nhân <mã> (hẹn <giờ>)" / "Lỗi: Không còn lịch hẹn"
    4: menu phụ → switch(lich, "1"/"2") → "Đang dùng giải pháp i" / "Lỗi: ..."
    5: benchmark((100, 200, 400)) → in bảng
    6: "Tạm biệt!" → dừng
    khác: "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

Mọi ValueError được bắt và in `Lỗi: ...`; chương trình không dừng vì dữ liệu sai.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

**Giải pháp 1 — thêm vào cuối rồi xếp lại cả lịch**: giữ lịch ở trạng thái bất kỳ; mỗi lần thêm, đẩy lịch hẹn mới xuống cuối rồi xếp lại toàn bộ bằng Insertion sort tự cài, rồi tìm vị trí của lịch hẹn mới. Mỗi lần `add` tốn O(n²) vì phải xếp lại n+1 phần tử.

Hình lịch mẫu khi thêm `VM1005` lúc 07:00 (bẫy: xếp lại từ trạng thái chưa xếp):

```text
trước khi xếp lại: [(08:30,VM1001), (07:45,VM1002), (10:15,VM1003), (08:30,VM1004), (07:00,VM1005)]
sau khi xếp lại:   [(07:00,VM1005), (07:45,VM1002), (08:30,VM1001), (08:30,VM1004), (10:15,VM1003)]
→ VM1005 đứng thứ 1
```

Mã giả:
```text
add(mã, giờ):
    mã = check_code(mã); nếu trùng → lỗi
    giờ = check_time(giờ)
    thêm (giờ, mã) vào CUỐI list
    xếp lại CẢ list (Insertion sort)
    trả về vị trí (tính từ 1) của (giờ, mã) trong list đã xếp
```

**Giải pháp 2 — chèn đúng chỗ, không xếp lại cả lịch**: lịch **luôn ở trạng thái đã xếp**; thêm mới chỉ duyệt từ đầu tìm chỗ đầu tiên mà cặp (giờ, mã) mới nhỏ hơn phần tử đang có, rồi chèn vào đó.

```text
trước: [(07:45,VM1002), (08:30,VM1001), (08:30,VM1004), (10:15,VM1003)]
chèn (07:00,VM1005): 07:00 < 07:45 → chèn vào đầu
sau:   [(07:00,VM1005), (07:45,VM1002), (08:30,VM1001), (08:30,VM1004), (10:15,VM1003)]
→ VM1005 đứng thứ 1, không cần xếp lại gì
```

Mã giả:
```text
add(mã, giờ):
    mã = check_code(mã); nếu trùng → lỗi
    giờ = check_time(giờ)
    i = 0; duyệt list: tìm i đầu tiên mà (giờ, mã) < (giờ_i, mã_i)
    chèn (giờ, mã) vào vị trí i
    trả về i + 1
```

Cả hai dùng chung một `set` mã để kiểm tra "Mã hẹn đã có" nhanh O(1); `pop_next` lấy phần tử đầu; `switch` tạo sổ mới của lớp được chọn từ `snapshot()` (đã theo thứ tự khám) nên lịch và mã đã dùng giữ nguyên.

## 4. Số phép so sánh mỗi lần thêm

So sánh ở đây là phép so cặp (giờ, mã) khi tìm vị trí:

| | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Một lần `add` | xếp lại cả lịch: ~n²/4 so sánh (Insertion sort trên dữ liệu ngẫu nhiên) + n so tìm vị trí | duyệt từ đầu tới chỗ chèn: trung bình ~n/2 so sánh |
| n lần `add` (xây lịch từ rỗng) | ~n³/12 so sánh — O(n³) | ~n²/4 so sánh — O(n²) |

Ví dụ n = 400: giải pháp 1 ~5,3 triệu so sánh, giải pháp 2 ~40.000 — chênh hơn 100 lần, đúng như số đo ở mục 5.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ mỗi lần thêm | O(n²) (xếp lại cả lịch) | O(n) (chèn đúng chỗ) |
| Tốc độ cả n lần thêm | O(n³) — 456,5 ms ở n=400 | O(n²) — 3,4 ms ở n=400 (nhanh ~130 lần) |
| Bộ nhớ | một list + set mã | như giải pháp 1 (không tốn thêm) |
| Dễ đọc, dễ bảo trì | Ý tưởng "thêm rồi xếp" dễ hiểu nhưng mã có thêm bước xếp và tìm vị trí | Đơn giản hơn: duyệt, chèn — nhưng phải giữ bất biến "lịch luôn đã xếp" khi sửa code |
| Phù hợp bối cảnh | Lịch rất nhỏ, thêm thưa | Hàng nghìn lượt thêm mỗi ngày — đúng bối cảnh Vinmec |

Số đo chức năng 5 (máy chạy kiểm tra, Python 3.14.5, Windows x64; số đề đưa từ máy soạn đề 3.13.18):

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 100 | 8.7 | 0.3 |
| 200 | 51.3 | 0.9 |
| 400 | 456.5 | 3.4 |

Khi n gấp đôi: giải pháp 1 tăng ~8 lần (n³), giải pháp 2 tăng ~4 lần (n²) — khớp bảng trên.

## 6. Lựa chọn

**Chọn giải pháp 2.** Lịch hẹn đến liên tục cả ngày và điều dưỡng gọi theo giờ nên lịch phải luôn đúng thứ tự: giải pháp 2 chèn đúng chỗ ngay khi thêm (O(n) mỗi lần, không xếp lại cả lịch), trong khi giải pháp 1 phải xếp lại toàn bộ lịch mỗi lần thêm (O(n²) mỗi lần) — với 5.000 lịch hẹn chênh hàng trăm lần (giải pháp 2 vượt ràng buộc 2 giây của bẫy 4, giải pháp 1 thì không). Giải pháp 1 chỉ hợp khi lịch rất nhỏ hoặc thêm rất thưa.
