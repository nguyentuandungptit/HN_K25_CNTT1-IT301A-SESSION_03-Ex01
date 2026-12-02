# Phân tích & Thiết kế — Circle K Cash Book CLI

## 1. Phân tích Input / Output và Luồng chương trình

### 1.1. Bảng Input / Output theo chức năng (trường hợp thường & 5 bẫy)

Khởi tạo đầu ca: `OPENING = 2.000.000đ`, dữ liệu mẫu gồm 6 giao dịch `GD001` đến `GD006` (số dư đầu phiên sau mẫu là `3.150.000đ`).

| Chức năng / Bẫy | Input | Output / Hành vi |
|---|---|---|
| **1.1 Xem toàn bộ kèm số dư** | Chọn menu `1` -> chọn `1` | In từng dòng `<mã> \| <loại> \| <số tiền> \| số dư <số dư sau gd>` bằng **1 lượt duyệt** từ đầu sổ; sổ rỗng không in dòng giao dịch. |
| **1.2 Xem k giao dịch gần nhất** | Chọn menu `1` -> chọn `2` -> nhập `k` nguyên dương (ví dụ `2`) | In tối đa `k` giao dịch cuối cùng theo thứ tự **mới nhất trước** (`GD007` rồi `GD006`), định dạng `<mã> \| <loại> \| <số tiền>`. Nếu `k > len(book)`, in toàn bộ sổ theo chiều ngược. |
| **2. Ghi giao dịch (THU/CHI)** | Chọn menu `2` -> nhập loại (`thu`/`THU`/`chi`/`CHI`, có thể có khoảng trắng) và số tiền nguyên dương | Chuẩn hóa loại thành chữ hoa, tự sinh mã tiếp theo (`GD007`, `GD008`, ..., `GD1000`), thêm vào cuối sổ và in `Đã ghi <mã>. Số dư: <tiền>`. |
| **3.1 Báo cáo tổng hợp** | Chọn menu `3` -> chọn `1` | In `Tổng thu: <tiền>`, `Tổng chi: <tiền>`, `Số dư: <tiền>` tính trong 1 lượt duyệt. |
| **3.2 Top 3 khoản chi lớn nhất** | Chọn menu `3` -> chọn `2` | In tối đa 3 khoản `CHI` có số tiền lớn nhất (giảm dần); **không làm thay đổi thứ tự sổ gốc**. |
| **4. Đo hiệu năng** | Chọn menu `4` | Chạy `benchmark()` trên sổ giả lập `n = 20.000, 40.000, 80.000`, in bảng `n \| tính số dư (ms) \| getsizeof list sổ (byte)` kèm hệ số tăng so với mốc trước. |
| **5. Thoát** | Chọn menu `5` (hoặc `EOF` khi đóng `stdin`) | Chọn `5` in `Chốt ca với số dư <tiền>. Tạm biệt!` rồi kết thúc; nếu gặp `EOF` bất ngờ thì thoát sạch với mã `0` mà không văng lỗi. |
| **Bẫy 1 — Chi vượt quỹ** | Loại `CHI` và `số tiền > số dư hiện tại` | Ném/in `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`, **giữ nguyên sổ**. Nếu `số tiền == số dư` thì hợp lệ và số dư về `0đ` (nhưng lần chi `1đ` tiếp theo bị từ chối với `số dư 0đ`). |
| **Bẫy 2 — Dữ liệu sai** | Loại khác `THU`/`CHI` (vd `VAY`, `""`); số tiền `0`, `-5`, `1.5`, `1_000`, `²`, chữ; hoặc `k` không nguyên dương | Từ chối ghi/xem, giữ nguyên sổ và quay về menu chính; in đúng thông báo: `Lỗi: Loại giao dịch phải là THU hoặc CHI.`, `Lỗi: Số tiền phải là số nguyên dương.`, hoặc `Lỗi: Số giao dịch phải là số nguyên dương`. |
| **Bẫy 3 — Sổ dài (40.000 dòng)** | `make_big_book(40_000)` | Thuật toán 1 lượt duyệt `O(n)` tính xong trong vài mili-giây (`< 1 giây`). |
| **Bẫy 4 — Khoản chi bằng nhau / rỗng** | Nhiều khoản `CHI` cùng số tiền hoặc sổ chưa có khoản `CHI` nào | Bằng nhau thì giữ đúng thứ tự xuất hiện trước trong sổ (nhờ tính ổn định của `sorted`); chưa có khoản chi nào thì in `Chưa có khoản chi nào.` |
| **Bẫy 5 — Menu sai** | Menu chính ngoài `1..5`; menu phụ ngoài `1..2` | Menu chính in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ in `Lựa chọn không hợp lệ.` và quay về menu chính, không dừng chương trình. |

### 1.2. Luồng chương trình (Mã giả)

```text
KHỞI TẠO book = make_book()

LẶP VÔ HẠN:
    IN menu chính (1..5)
    ĐỌC choice (nếu EOF -> THOÁT vòng lặp)

    NẾU choice == "1":
        IN menu phụ 1 ("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
        ĐỌC sub
        NẾU sub == "1":
            CHO mỗi (tx, balance) TRONG running_balances(book):
                IN tx và balance
        NGƯỢC LẠI NẾU sub == "2":
            ĐỌC k (chỉ chấp nhận chữ số ASCII nguyên dương > 0)
            NẾU k không hợp lệ: IN "Lỗi: Số giao dịch phải là số nguyên dương"
            NGƯỢC LẠI: IN recent_transactions(book, k)
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "2":
        ĐỌC raw_type, raw_amount
        CHUYỂN đổi raw_amount sang số nguyên dương ASCII (không hợp lệ -> giữ chuỗi gốc)
        THỬ gọi tx, bal = add_tx(book, raw_type, amount_arg):
            IN "Đã ghi <tx[0]>. Số dư: <bal>"
        BẮT ValueError e:
            IN e

    NGƯỢC LẠI NẾU choice == "3":
        IN menu phụ 3
        ĐỌC sub
        NẾU sub == "1":
            total_in, total_out, bal = summary(book)
            IN Tổng thu, Tổng chi, Số dư
        NGƯỢC LẠI NẾU sub == "2":
            expenses = top_expenses(book, 3)
            NẾU rỗng: IN "Chưa có khoản chi nào."
            NGƯỢC LẠI: IN từng dòng trong expenses
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "4":
        CHẠY benchmark() và IN bảng số đo

    NGƯỢC LẠI NẾU choice == "5":
        IN "Chốt ca với số dư <current_balance(book)>. Tạm biệt!"
        THOÁT vòng lặp

    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. So sánh hai cách tính số dư từng dòng

Giả sử sổ có $n$ giao dịch, với mỗi dòng thứ $i$ ($1 \le i \le n$) cần biết số dư ngay sau giao dịch $i$:

| Tiêu chí | Cách 1: Cộng lại từ đầu cho mỗi dòng | Cách 2: Một lượt duyệt (Running Balance) |
|---|---|---|
| **Cách làm** | Tại dòng $i$, lặp lại từ $1 \to i$ để cộng/trừ vào `OPENING`. | Khởi tạo `balance = OPENING`, duyệt đúng 1 vòng $1 \to n$, mỗi bước cập nhật `balance` và ghi nhận ngay. |
| **Số phép cộng/trừ theo $n$** | $1 + 2 + \dots + n = \dfrac{n(n + 1)}{2}$ | $n$ |
| **Độ phức tạp thời gian (Big-O)** | $O(n^2)$ | $O(n)$ |
| **Với $n = 40.000$ giao dịch** | $\dfrac{40.000 \times 40.001}{2} \approx 800.020.000$ phép lặp/cộng. Trong Python thuần (khoảng vài chục triệu vòng lặp đơn/giây), cách này ước tính mất khoảng **20–45 giây** (khiến giao diện CLI bị đứng hình rõ rệt). | Đúng **40.000** phép cộng/trừ. Đo thực tế `running_balances(make_big_book(40_000))` trên máy chỉ mất **7,80 ms** (`0,0078 giây`), đáp ứng rất thoải mái ngưỡng `< 1 giây`. |

---

## 3. Kết quả đo hiệu năng (Chức năng 4) và phân tích bộ nhớ

### 3.1. Bảng số đo thực tế trên máy

Môi trường đo: **Python 3.14.10** (64-bit Linux), chạy qua `so_quy.benchmark()` (trung bình `timeit` trên `number=10` lượt tính `current_balance` và `sys.getsizeof` của list sổ):

| n | tính số dư (ms) | Hệ số thời gian khi n x2 | getsizeof list sổ (byte) | Hệ số getsizeof khi n x2 |
|---:|---:|---:|---:|---:|
| 20000 | 1.00 | — | 173016 | — |
| 40000 | 2.17 | x2.2 (`2.17 / 1.00`) | 351064 | x2.03 (`351064 / 173016`) |
| 80000 | 4.54 | x2.1 (`4.54 / 2.17`) | 711960 | x2.03 (`711960 / 351064`) |

### 3.2. Nhận xét khi $n$ tăng gấp đôi

- **Thời gian chạy:** Khi $n$ tăng gấp đôi (`20.000 -> 40.000 -> 80.000`), thời gian tính số dư cuối tăng lần lượt **~2,17 lần** và **~2,09 lần** (xấp xỉ $2\times$), đúng với đặc trưng tuyến tính $O(n)$.
- **Bộ nhớ list sổ (`sys.getsizeof`):** Cũng tăng xấp xỉ **2,03 lần** mỗi khi $n$ tăng gấp đôi (`173.016 -> 351.064 -> 711.960` byte). Giá trị này không chẵn đúng `n * 8` mà dư nhẹ do CPython cấp phát dư (over-allocation) mảng con trỏ bên trong khi dùng `list.append()`, để giảm số lần cấp phát lại bộ nhớ.

### 3.3. `sys.getsizeof` của list sổ có tính các list con không?

**Không.** Trong Python, `sys.getsizeof(big_book)` là phép đo **nông (shallow)**: nó chỉ tính phần header của đối tượng `list` ngoài (56 byte trên 64-bit) cộng với mảng con trỏ tham chiếu tới các phần tử (`8 byte` mỗi slot con trỏ đã cấp phát: ví dụ `56 + 21.620 * 8 = 173.016` byte cho 20.000 phần tử).

Nó **không** cộng kích thước của từng list con `[mã, loại, số_tiền]` nằm bên trong (đo thực tế trên máy: mỗi list con chiếm thêm `80` byte riêng, chưa kể các chuỗi `str` và số `int` bên trong list con đó). Vì vậy tổng bộ nhớ RAM thực tế của toàn bộ sổ giao dịch sẽ lớn hơn đáng kể so với con số `sys.getsizeof(big_book)` trả về.
