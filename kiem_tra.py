"""Bộ kiểm thử tự động 6 mục cho Circle K Cash Book CLI."""

import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAIN_PATH = BASE_DIR / "main.py"


def test_muc_1_so_du_mot_luot():
    """Mục 1: Kiểm tra dữ liệu mẫu, bản sao độc lập và tính số dư 1 lượt duyệt."""
    import so_quy

    assert so_quy.OPENING == 2_000_000, "Quỹ đầu ca phải là 2.000.000đ"

    book = so_quy.make_book()
    assert len(book) == 6, "Sổ mẫu phải có đúng 6 giao dịch"
    assert book == [
        ["GD001", "THU", 450_000],
        ["GD002", "CHI", 120_000],
        ["GD003", "THU", 980_000],
        ["GD004", "CHI", 300_000],
        ["GD005", "THU", 215_000],
        ["GD006", "CHI", 75_000],
    ]

    # Kiểm tra sao chép sâu: sửa bản sao không làm hỏng make_book() lần sau
    book[0][2] = 999
    assert so_quy.make_book()[0][2] == 450_000, "make_book() phải trả về bản sao độc lập"

    # Tính số dư từng dòng trong một lượt duyệt
    book = so_quy.make_book()
    rows = so_quy.running_balances(book)
    balances = [bal for _, bal in rows]
    assert balances == [2_450_000, 2_330_000, 3_310_000, 3_010_000, 3_225_000, 3_150_000]
    assert so_quy.current_balance(book) == 3_150_000
    assert so_quy.format_vnd(3_150_000) == "3.150.000đ"
    assert so_quy.format_vnd(0) == "0đ"

    # Biên sổ rỗng
    assert so_quy.running_balances([]) == []
    assert so_quy.current_balance([]) == 2_000_000

    # Biên 40.000 giao dịch phải xong dưới 1 giây
    big_book = so_quy.make_big_book(40_000)
    assert len(big_book) == 40_000
    assert so_quy.current_balance(big_book) >= 0
    t0 = time.perf_counter()
    big_rows = so_quy.running_balances(big_book)
    elapsed = time.perf_counter() - t0
    assert len(big_rows) == 40_000
    assert elapsed < 1.0, f"Quá chậm: {elapsed:.3f}s >= 1.0s"


def _expect_value_error(fn, expected_msg):
    """Kiểm tra hàm phải ném ValueError chứa đúng thông báo kỳ vọng."""
    try:
        fn()
    except ValueError as err:
        assert str(err) == expected_msg, f"Sai thông báo: {err!r} != {expected_msg!r}"
    else:
        raise AssertionError(f"Không ném ValueError như kỳ vọng: {expected_msg!r}")


def test_muc_2_ghi_va_bay_1():
    """Mục 2: Ghi giao dịch THU/CHI, mã tự sinh, chi hết về 0 và Bẫy 1 chi vượt quỹ."""
    import so_quy

    book = so_quy.make_book()
    tx7, bal7 = so_quy.add_tx(book, "chi", 500_000)
    assert tx7 == ["GD007", "CHI", 500_000]
    assert bal7 == 2_650_000

    tx8, bal8 = so_quy.add_tx(book, " thu ", 350_000)
    assert tx8 == ["GD008", "THU", 350_000]
    assert bal8 == 3_000_000

    # Chi đúng bằng số dư hiện tại -> hợp lệ, số dư về 0
    tx9, bal9 = so_quy.add_tx(book, "CHI", 3_000_000)
    assert tx9 == ["GD009", "CHI", 3_000_000]
    assert bal9 == 0

    snapshot = [tx[:] for tx in book]
    _expect_value_error(
        lambda: so_quy.add_tx(book, "CHI", 1),
        "Lỗi: Không đủ tiền trong quỹ: số dư 0đ",
    )
    assert book == snapshot, "Sổ phải giữ nguyên khi chi vượt quỹ lúc số dư bằng 0"

    # Chi vượt quỹ trên sổ mẫu
    fresh = so_quy.make_book()
    _expect_value_error(
        lambda: so_quy.add_tx(fresh, "CHI", 4_000_000),
        "Lỗi: Không đủ tiền trong quỹ: số dư 3.150.000đ",
    )
    assert len(fresh) == 6

    # Định dạng mã giao dịch từ 1000 trở lên
    big = so_quy.make_big_book(999)
    tx1000, _ = so_quy.add_tx(big, "THU", 10_000)
    assert tx1000[0] == "GD1000"


def test_muc_3_bay_2_du_lieu_sai():
    """Mục 3: Kiểm tra Bẫy 2 cho loại giao dịch, số tiền và k giao dịch gần nhất."""
    import so_quy

    book = so_quy.make_book()
    snapshot = [tx[:] for tx in book]

    for bad_type in ("VAY", "", 123):
        _expect_value_error(
            lambda t=bad_type: so_quy.add_tx(book, t, 100_000),
            "Lỗi: Loại giao dịch phải là THU hoặc CHI.",
        )

    for bad_amount in (0, -5, 1.5, "abc", True):
        _expect_value_error(
            lambda a=bad_amount: so_quy.add_tx(book, "THU", a),
            "Lỗi: Số tiền phải là số nguyên dương.",
        )
    assert book == snapshot, "Dữ liệu sai không được làm thay đổi sổ"

    for bad_k in (0, -2, 1.5, "2", False):
        _expect_value_error(
            lambda k=bad_k: so_quy.recent_transactions(book, k),
            "Lỗi: Số giao dịch phải là số nguyên dương",
        )

    assert so_quy.recent_transactions(book, 2) == [
        ["GD006", "CHI", 75_000],
        ["GD005", "THU", 215_000],
    ]
    all_recent = so_quy.recent_transactions(book, 999)
    assert len(all_recent) == 6
    assert all_recent[0][0] == "GD006" and all_recent[-1][0] == "GD001"
    assert so_quy.recent_transactions([], 5) == []


def test_muc_4_bao_cao_va_bay_4():
    """Mục 4: Tổng thu/chi/số dư, top 3 khoản chi giữ thứ tự và không đổi sổ gốc."""
    import so_quy

    assert so_quy.summary(so_quy.make_book()) == (1_645_000, 495_000, 3_150_000)
    assert so_quy.summary([]) == (0, 0, 2_000_000)

    sample = [
        ["GD001", "CHI", 200_000],
        ["GD002", "THU", 500_000],
        ["GD003", "CHI", 200_000],
        ["GD004", "CHI", 300_000],
        ["GD005", "CHI", 200_000],
    ]
    before = [tx[:] for tx in sample]
    top3 = so_quy.top_expenses(sample, 3)
    assert top3 == [
        ["GD004", "CHI", 300_000],
        ["GD001", "CHI", 200_000],
        ["GD003", "CHI", 200_000],
    ], "Khi khoản chi bằng nhau phải giữ thứ tự xuất hiện trong sổ"
    assert sample == before, "top_expenses không được làm đổi sổ gốc"

    only_in = [["GD001", "THU", 100_000]]
    assert so_quy.top_expenses(only_in, 3) == []


def test_muc_5_hieu_nang_va_benchmark():
    """Mục 5: Kiểm tra hiệu năng Bẫy 3 (< 1s với 40k) và hàm benchmark 3 mốc."""
    import so_quy

    big_40k = so_quy.make_big_book(40_000)
    t0 = time.perf_counter()
    rows = so_quy.running_balances(big_40k)
    elapsed = time.perf_counter() - t0
    assert len(rows) == 40_000
    assert elapsed < 1.0, f"40.000 dòng mất {elapsed:.3f}s >= 1.0s"

    results = so_quy.benchmark()
    assert [row[0] for row in results] == [20_000, 40_000, 80_000]
    for idx, (_, ms, size_bytes, ratio) in enumerate(results):
        assert ms > 0
        assert size_bytes > 0
        if idx == 0:
            assert ratio is None
        else:
            assert ratio is not None and ratio > 0


def test_muc_6_cli_end_to_end():
    """Mục 6: Chạy tích hợp main.py với đủ 5 chức năng, bẫy dữ liệu và thoát."""
    assert MAIN_PATH.exists(), "Chưa có file main.py"

    scripted_inputs = "\n".join([  # noqa: FLY002
        "1", "1",                  # Xem toàn bộ kèm số dư
        "2", "chi", " 500000 ",    # Ghi GD007 hợp lệ (có khoảng trắng)
        "1", "2", " 2 ",           # Xem 2 giao dịch gần nhất (k có khoảng trắng)
        "1", "2", "0",             # Bẫy 2: k = 0
        "1", "2", "+2",            # Bẫy 2: k có dấu +
        "1", "2", "1_000",         # Bẫy 2: k có gạch dưới
        "1", "2", "²",             # Bẫy 2: k Unicode không phải ASCII
        "1", "2", "",              # Bẫy 2: k rỗng
        "1", "2", "   ",           # Bẫy 2: k toàn khoảng trắng
        "1", "9",                  # Bẫy 5: menu phụ 1 sai
        "2", "VAY", "1000",        # Bẫy 2: loại sai
        "2", "THU", "1.5",         # Bẫy 2: số thập phân
        "2", "THU", "-5",          # Bẫy 2: số âm
        "2", "THU", "0",           # Bẫy 2: bằng 0
        "2", "THU", "1_000",       # Bẫy 2: gạch dưới
        "2", "THU", "²",           # Bẫy 2: chữ số Unicode không phải ASCII
        "2", "THU", "+500000",     # Bẫy 2: có dấu +
        "2", "THU", "500.000",     # Bẫy 2: có dấu chấm phân tách
        "2", "THU", "",            # Bẫy 2: chuỗi rỗng
        "2", "THU", "   ",         # Bẫy 2: toàn khoảng trắng
        "2", "THU", "9" * 5000,    # Bẫy 2: vượt giới hạn 4300 chữ số của int()
        "2", "CHI", "9000000",     # Bẫy 1: chi vượt quỹ
        "3", "1",                  # Báo cáo tổng hợp
        "3", "2",                  # Top 3 khoản chi
        "3", "9",                  # Bẫy 5: menu phụ 3 sai
        "4",                       # Đo hiệu năng
        "9",                       # Bẫy 5: menu chính sai
        "5",                       # Thoát
    ]) + "\n"

    proc = subprocess.run(
        [sys.executable, str(MAIN_PATH)],
        input=scripted_inputs,
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 0, f"main.py lỗi thoát {proc.returncode}: {proc.stderr}"
    out = proc.stdout

    expected_snippets = [
        "===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====",
        "GD001 | THU | 450.000đ | số dư 2.450.000đ",
        "GD006 | CHI | 75.000đ | số dư 3.150.000đ",
        "Đã ghi GD007. Số dư: 2.650.000đ",
        "Lỗi: Số giao dịch phải là số nguyên dương",
        "Lựa chọn không hợp lệ.",
        "Lỗi: Loại giao dịch phải là THU hoặc CHI.",
        "Lỗi: Số tiền phải là số nguyên dương.",
        "Lỗi: Không đủ tiền trong quỹ: số dư 2.650.000đ",
        "Tổng thu: 1.645.000đ",
        "Tổng chi: 995.000đ",
        "Số dư: 2.650.000đ",
        "GD007 | CHI | 500.000đ",
        "GD004 | CHI | 300.000đ",
        "GD002 | CHI | 120.000đ",
        "n | tính số dư (ms) | getsizeof list sổ (byte)",
        "20000 | ",
        "40000 | ",
        "80000 | ",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Chốt ca với số dư 2.650.000đ. Tạm biệt!",
    ]
    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu chuỗi kỳ vọng trong output CLI: {snippet!r}"

    assert out.count("Lỗi: Số giao dịch phải là số nguyên dương") == 6
    assert out.count("Lỗi: Số tiền phải là số nguyên dương.") == 10

    # Kiểm tra thứ tự mới nhất trước của 2 giao dịch gần nhất
    idx_gd007 = out.index("GD007 | CHI | 500.000đ")
    idx_gd006 = out.index("GD006 | CHI | 75.000đ", idx_gd007)
    assert idx_gd007 < idx_gd006

    # Kiểm tra kết thúc luồng nhập đột ngột (EOF) không văng traceback
    eof_proc = subprocess.run(
        [sys.executable, str(MAIN_PATH)],
        input="1\n",
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert eof_proc.returncode == 0, f"EOF làm chương trình crash: {eof_proc.stderr}"


def main():
    """Chạy toàn bộ các mục kiểm tra hiện có."""
    checks = [
        ("Mục 1 — Dữ liệu mẫu & số dư 1 lượt duyệt", test_muc_1_so_du_mot_luot),
        ("Mục 2 — Ghi giao dịch & Bẫy 1 (chi vượt quỹ)", test_muc_2_ghi_va_bay_1),
        ("Mục 3 — Bẫy 2 (dữ liệu sai)", test_muc_3_bay_2_du_lieu_sai),
        ("Mục 4 — Báo cáo & Bẫy 4 (top chi, không đổi sổ)", test_muc_4_bao_cao_va_bay_4),
        ("Mục 5 — Bẫy 3 & benchmark hiệu năng", test_muc_5_hieu_nang_va_benchmark),
        ("Mục 6 — Kiểm thử tích hợp CLI main.py", test_muc_6_cli_end_to_end),
    ]
    for label, fn in checks:
        fn()
        print(f"[ĐẠT] {label}")
    print(f"Hoàn tất {len(checks)}/{len(checks)} mục kiểm tra.")


if __name__ == "__main__":
    main()
