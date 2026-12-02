"""Chương trình CLI quản lý sổ quỹ tiền mặt trong ca Circle K Lê Lợi."""

import so_quy


def parse_positive_int(raw):
    """Chuyển chuỗi nhập thành số nguyên dương thuần ASCII; sai trả về None."""
    cleaned = raw.strip()
    if not cleaned or not cleaned.isascii() or not cleaned.isdigit():
        return None
    try:
        value = int(cleaned)
    except ValueError:
        return None
    return value if value > 0 else None


def _print_main_menu():
    """In menu chính của chương trình."""
    print("===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====")
    print("1. Xem sổ quỹ")
    print("2. Ghi giao dịch")
    print("3. Báo cáo")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def _handle_view(book):
    """Xử lý Chức năng 1: xem toàn bộ kèm số dư hoặc k giao dịch gần nhất."""
    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    sub = input("Chọn cách xem: ").strip()
    if sub == "1":
        for tx, balance in so_quy.running_balances(book):
            print(f"{tx[0]} | {tx[1]} | {so_quy.format_vnd(tx[2])} | số dư {so_quy.format_vnd(balance)}")
    elif sub == "2":
        k = parse_positive_int(input("Số giao dịch: "))
        if k is None:
            print("Lỗi: Số giao dịch phải là số nguyên dương")
            return
        for tx in so_quy.recent_transactions(book, k):
            print(f"{tx[0]} | {tx[1]} | {so_quy.format_vnd(tx[2])}")
    else:
        print("Lựa chọn không hợp lệ.")


def _handle_add(book):
    """Xử lý Chức năng 2: nhập loại và số tiền rồi ghi vào sổ quỹ."""
    raw_type = input("Loại (THU/CHI): ")
    raw_amount = input("Số tiền (đồng): ")
    parsed_amount = parse_positive_int(raw_amount)
    amount_arg = parsed_amount if parsed_amount is not None else raw_amount
    try:
        tx, new_balance = so_quy.add_tx(book, raw_type, amount_arg)
    except ValueError as err:
        print(err)
        return
    print(f"Đã ghi {tx[0]}. Số dư: {so_quy.format_vnd(new_balance)}")


def _handle_report(book):
    """Xử lý Chức năng 3: tổng thu/chi/số dư hoặc top 3 khoản chi lớn nhất."""
    print("1. Tổng thu, tổng chi, số dư  2. Top 3 khoản chi lớn nhất")
    sub = input("Chọn báo cáo: ").strip()
    if sub == "1":
        total_in, total_out, balance = so_quy.summary(book)
        print(f"Tổng thu: {so_quy.format_vnd(total_in)}")
        print(f"Tổng chi: {so_quy.format_vnd(total_out)}")
        print(f"Số dư: {so_quy.format_vnd(balance)}")
    elif sub == "2":
        expenses = so_quy.top_expenses(book, 3)
        if not expenses:
            print("Chưa có khoản chi nào.")
            return
        for tx in expenses:
            print(f"{tx[0]} | {tx[1]} | {so_quy.format_vnd(tx[2])}")
    else:
        print("Lựa chọn không hợp lệ.")


def _handle_benchmark():
    """Xử lý Chức năng 4: đo thời gian tính số dư và getsizeof với sổ lớn."""
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    for n, ms_per_run, size_bytes, ratio in so_quy.benchmark():
        ms_text = f"{ms_per_run:.2f}" if ratio is None else f"{ms_per_run:.2f} (x{ratio:.1f})"
        print(f"{n} | {ms_text} | {size_bytes}")


def main():
    """Vòng lặp điều khiển menu CLI sổ quỹ trong ca."""
    book = so_quy.make_book()
    while True:
        _print_main_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                _handle_view(book)
            elif choice == "2":
                _handle_add(book)
            elif choice == "3":
                _handle_report(book)
            elif choice == "4":
                _handle_benchmark()
            elif choice == "5":
                final_bal = so_quy.current_balance(book)
                print(f"Chốt ca với số dư {so_quy.format_vnd(final_bal)}. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:
            # Thoát êm nếu luồng nhập chuẩn kết thúc bất ngờ
            break
        print()


if __name__ == "__main__":
    main()
