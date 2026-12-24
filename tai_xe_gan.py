"""Tìm k tài xế gần nhất cho một đơn giao hàng Ahamove: hai giải pháp cùng kết quả, đo so sánh."""
import random
import timeit


def make_drivers():
    """Có sẵn. Dữ liệu mẫu: list [mã tài xế, khoảng cách tới điểm lấy hàng (mét)]."""
    return [["AH201", 1800], ["AH202", 650], ["AH203", 3200], ["AH204", 650], ["AH205", 120], ["AH206", 940]]


def _is_closer(driver_a, driver_b):
    """Trả về True nếu driver_a đứng trước driver_b (gần hơn, hoặc cùng khoảng cách nhưng mã nhỏ hơn)."""
    if driver_a[1] != driver_b[1]:
        return driver_a[1] < driver_b[1]
    return driver_a[0] < driver_b[0]


def add_driver(drivers, code, distance_text):
    """Thêm tài xế đang rảnh; mã AH + 3 chữ số, không trùng; khoảng cách nguyên 0 đến 20000; trả mã."""
    clean_code = code.strip().upper()
    if len(clean_code) != 5 or clean_code[:2] != "AH" or not clean_code[2:].isdigit():
        raise ValueError("Mã tài xế phải có dạng AH và 3 chữ số")

    for driver in drivers:
        if driver[0] == clean_code:
            raise ValueError(f"Tài xế đã có: {clean_code}")

    dist_str = distance_text.strip()
    if not dist_str.isdigit():
        raise ValueError("Khoảng cách phải là số nguyên từ 0 đến 20000")
    distance = int(dist_str)
    if not (0 <= distance <= 20000):
        raise ValueError("Khoảng cách phải là số nguyên từ 0 đến 20000")

    drivers.append([clean_code, distance])
    return clean_code


def check_k(drivers, k_text):
    """Có sẵn. k là số nguyên từ 1 đến min(10, số tài xế); trả k."""
    m = min(10, len(drivers))
    t = k_text.strip()
    if not t.isdigit() or not 1 <= int(t) <= m:
        raise ValueError("Số tài xế phải từ 1 đến %d" % m)
    return int(t)


def nearest_v1(drivers, k_text):
    """Giải pháp 1: k tài xế gần nhất [mã, mét], gần trước, cùng khoảng cách theo mã; không sửa drivers.

    Ý tưởng: Sao chép danh sách rồi dùng sắp xếp chọn (Selection Sort) toàn bộ theo
    (khoảng cách, mã), sau đó lấy k phần tử đầu.
    Độ phức tạp: Thời gian O(n^2), bộ nhớ phụ O(n).
    """
    k = check_k(drivers, k_text)
    copied = [item[:] for item in drivers]
    n = len(copied)
    for i in range(n - 1):
        best_idx = i
        for j in range(i + 1, n):
            if _is_closer(copied[j], copied[best_idx]):
                best_idx = j
        if best_idx != i:
            copied[i], copied[best_idx] = copied[best_idx], copied[i]
    return copied[:k]


def nearest_v2(drivers, k_text):
    """Giải pháp 2: cùng kết quả với giải pháp 1; không xếp cả danh sách.

    Ý tưởng: Duy trì danh sách top gồm tối đa k tài xế gần nhất luôn có thứ tự tăng dần.
    Với mỗi tài xế, chỉ chèn vào top nếu top chưa đủ k hoặc tài xế này gần hơn phần tử cuối của top.
    Độ phức tạp: Thời gian O(n * k) (với k <= 10 thì là O(n)), bộ nhớ phụ O(k).
    """
    k = check_k(drivers, k_text)
    top = []
    for driver in drivers:
        if len(top) == k and not _is_closer(driver, top[-1]):
            continue
        # Chèn bản sao vào đúng vị trí để giữ top luôn tăng dần
        pos = len(top)
        while pos > 0 and _is_closer(driver, top[pos - 1]):
            pos -= 1
        top.insert(pos, driver[:])
        if len(top) > k:
            top.pop()
    return top


def benchmark(sizes=(1000, 2000, 4000), k="5"):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2) trên n tài xế ngẫu nhiên (hạt giống 8)."""
    rng = random.Random(8)
    rows = []
    for n in sizes:
        sample = [["AH%03d" % (i % 1000), rng.randint(0, 20000)] for i in range(n)]
        ms_v1 = timeit.timeit(lambda: nearest_v1(sample, k), number=1) * 1000
        ms_v2 = timeit.timeit(lambda: nearest_v2(sample, k), number=1) * 1000
        rows.append((n, round(ms_v1, 1), round(ms_v2, 1)))
    return rows
