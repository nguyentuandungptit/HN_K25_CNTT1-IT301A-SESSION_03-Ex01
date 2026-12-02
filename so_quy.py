"""Module nghiệp vụ sổ quỹ tiền mặt trong ca cho Circle K Lê Lợi.

Mọi hàm nghiệp vụ trong module này đều thuần túy trên dữ liệu,
không gọi input() hay print().
"""

import sys
import timeit

OPENING = 2_000_000

# Dữ liệu mẫu 6 giao dịch ban đầu trong ca
_SAMPLE_BOOK = [
    ["GD001", "THU", 450_000],
    ["GD002", "CHI", 120_000],
    ["GD003", "THU", 980_000],
    ["GD004", "CHI", 300_000],
    ["GD005", "THU", 215_000],
    ["GD006", "CHI", 75_000],
]


def make_book():
    """Trả về bản sao độc lập gồm 6 giao dịch mẫu GD001 đến GD006."""
    return [tx[:] for tx in _SAMPLE_BOOK]


def make_big_book(n):
    """Sinh sổ giả lập gồm n giao dịch hợp lệ để đo hiệu năng và bộ nhớ."""
    book = []
    for idx in range(1, n + 1):
        code = f"GD{idx:05d}"
        if idx % 3 == 0:
            # Khoản chi nhỏ hơn các khoản thu trước đó để quỹ luôn dương
            amount = 40_000 + (idx % 4) * 10_000
            book.append([code, "CHI", amount])
        else:
            amount = 100_000 + (idx % 5) * 50_000
            book.append([code, "THU", amount])
    return book


def format_vnd(amount):
    """Định dạng số nguyên tiền đồng với dấu chấm phân tách hàng nghìn."""
    return f"{amount:,}".replace(",", ".") + "đ"


def current_balance(book, opening=OPENING):
    """Tính số dư hiện tại bằng một lượt duyệt O(n), không tạo list trung gian."""
    balance = opening
    for _, tx_type, amount in book:
        if tx_type == "THU":
            balance += amount
        else:
            balance -= amount
    return balance


def running_balances(book, opening=OPENING):
    """Tính số dư sau từng giao dịch trong đúng một lượt duyệt O(n).

    Trả về list các cặp (giao_dịch, số_dư_sau_gd), không làm đổi sổ gốc.
    """
    balance = opening
    result = []
    for tx in book:
        if tx[1] == "THU":
            balance += tx[2]
        else:
            balance -= tx[2]
        result.append((tx, balance))
    return result


def _is_positive_int(value):
    """Kiểm tra value là số nguyên dương (loại trừ bool, float, chuỗi)."""
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def add_tx(book, tx_type, amount, opening=OPENING):
    """Thêm giao dịch mới vào sổ quỹ và trả về (giao_dịch_mới, số_dư_mới).

    Quy chuẩn thông báo lỗi (ValueError):
    - Loại khác THU/CHI: "Lỗi: Loại giao dịch phải là THU hoặc CHI."
    - Số tiền không phải số nguyên dương: "Lỗi: Số tiền phải là số nguyên dương."
    - Khoản CHI lớn hơn số dư: "Lỗi: Không đủ tiền trong quỹ: số dư <tiền>"
    """
    kind = tx_type.strip().upper() if isinstance(tx_type, str) else ""
    if kind not in ("THU", "CHI"):
        raise ValueError("Lỗi: Loại giao dịch phải là THU hoặc CHI.")

    if not _is_positive_int(amount):
        raise ValueError("Lỗi: Số tiền phải là số nguyên dương.")

    balance = current_balance(book, opening)
    if kind == "CHI" and amount > balance:
        raise ValueError(f"Lỗi: Không đủ tiền trong quỹ: số dư {format_vnd(balance)}")

    code = f"GD{len(book) + 1:03d}"
    tx = [code, kind, amount]
    book.append(tx)
    new_balance = balance + amount if kind == "THU" else balance - amount
    return tx, new_balance


def recent_transactions(book, k):
    """Trả về tối đa k giao dịch gần nhất (mới nhất trước), không đổi sổ gốc."""
    if not _is_positive_int(k):
        raise ValueError("Lỗi: Số giao dịch phải là số nguyên dương")
    return list(reversed(book[-k:]))


def summary(book, opening=OPENING):
    """Tính tổng thu, tổng chi và số dư hiện tại trong một lượt duyệt O(n)."""
    total_in = 0
    total_out = 0
    for _, tx_type, amount in book:
        if tx_type == "THU":
            total_in += amount
        else:
            total_out += amount
    return total_in, total_out, opening + total_in - total_out


def top_expenses(book, n=3):
    """Trả về top n khoản chi lớn nhất, giữ thứ tự trong sổ khi bằng nhau."""
    expenses = [tx[:] for tx in book if tx[1] == "CHI"]
    # Timsort của Python ổn định nên các khoản chi bằng nhau giữ đúng thứ tự gốc
    return sorted(expenses, key=lambda tx: tx[2], reverse=True)[:n]


def benchmark(sizes=(20_000, 40_000, 80_000), number=10):
    """Đo thời gian tính số dư cuối (ms) và sys.getsizeof(list sổ) theo các mốc n."""
    results = []
    prev_ms = None
    for n in sizes:
        big_book = make_big_book(n)
        elapsed_sec = timeit.timeit(lambda b=big_book: current_balance(b), number=number)
        ms_per_run = (elapsed_sec / number) * 1000.0
        size_bytes = sys.getsizeof(big_book)
        ratio = (ms_per_run / prev_ms) if prev_ms else None
        results.append((n, ms_per_run, size_bytes, ratio))
        prev_ms = ms_per_run
    return results
