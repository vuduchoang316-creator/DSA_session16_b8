"""Chương trình menu dòng lệnh tìm tài xế gần nhất Ahamove. Chạy: python main.py"""
from tai_xe_gan import make_drivers, add_driver, nearest_v1, nearest_v2, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AHAMOVE - TÀI XẾ GẦN NHẤT =====")
    print("1. Tìm k tài xế gần nhất")
    print("2. Thêm tài xế đang rảnh")
    print("3. Chọn giải pháp")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    drivers = make_drivers()
    strategy = 2

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            k_text = input("Số tài xế cần tìm: ")
            try:
                finder = nearest_v1 if strategy == 1 else nearest_v2
                found = finder(drivers, k_text)
                formatted = ", ".join(f"{code} ({dist} m)" for code, dist in found)
                print(f"Giải pháp {strategy}: {formatted}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "2":
            code = input("Mã tài xế: ")
            distance_text = input("Khoảng cách (m): ")
            try:
                added_code = add_driver(drivers, code, distance_text)
                print(f"Đã thêm {added_code}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            print("1. Giải pháp 1 (sắp xếp toàn bộ)")
            print("2. Giải pháp 2 (giữ k phần tử gần nhất)")
            sub_choice = input("Chọn giải pháp (1-2): ").strip()
            if sub_choice in ("1", "2"):
                strategy = int(sub_choice)
                print(f"Đang dùng giải pháp {strategy}")
            else:
                print("Lỗi: Giải pháp phải là 1 hoặc 2")

        elif choice == "4":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms_v1, ms_v2 in benchmark():
                print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")

        elif choice == "5":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
