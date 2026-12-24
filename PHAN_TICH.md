# Phân tích và thiết kế: tài xế gần nhất Ahamove

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tìm `k` tài xế gần nhất** | `k_text: str` (số nguyên từ `1` đến `min(10, len(drivers))`) | `"Giải pháp <1\|2>: <mã1> (<d1> m), <mã2> (<d2> m), ..."` (gần trước; cùng khoảng cách thì mã nhỏ hơn trước) | **Bẫy 1** (cùng khoảng cách, VD `AH202` và `AH204` cùng `650 m`): in `AH202 (650 m), AH204 (650 m)`.<br>**Bẫy 2** (`k = 0`, `k > min(10, n)`, hoặc chữ): `"Lỗi: Số tài xế phải từ 1 đến <m>"`.<br>**Bẫy 3**: không làm thay đổi danh sách `drivers` gốc.<br>**Bẫy 4**: Giải pháp 2 xử lý 50.000 tài xế, `k = 5` trong `< 1` giây |
| **2. Thêm tài xế đang rảnh** | `code: str` (`AH` + 3 chữ số), `distance_text: str` (số nguyên `0..20000`) | `"Đã thêm <MÃ_CHUẨN>"` (chuẩn hóa chữ hoa, bỏ khoảng trắng 2 đầu, thêm `[MÃ_CHUẨN, distance]` vào `drivers`) | **Bẫy 5** (mã sai dạng): `"Lỗi: Mã tài xế phải có dạng AH và 3 chữ số"`.<br>**Bẫy 5** (mã trùng, kể cả khác chữ hoa/thường): `"Lỗi: Tài xế đã có: <MÃ_CHUẨN>"`.<br>**Bẫy 5** (khoảng cách `< 0`, `> 20000`, số thực, chữ): `"Lỗi: Khoảng cách phải là số nguyên từ 0 đến 20000"` |
| **3. Chọn giải pháp** | `sub_choice: str` (`"1"` hoặc `"2"`) | `"Đang dùng giải pháp <1\|2>"` | **Bẫy 5** (nhập khác `"1"` và `"2"`): `"Lỗi: Giải pháp phải là 1 hoặc 2"` (giữ nguyên giải pháp hiện tại) |
| **4. Đo so sánh hai giải pháp** | Không cần nhập thêm | Bảng 3 dòng với `n = 1000, 2000, 4000`, `k = 5`:<br>`n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | Sinh dữ liệu ngẫu nhiên với hạt giống `8`, không ảnh hưởng danh sách `drivers` đang thao tác |
| **5. Thoát / Nhập menu sai** | `choice: str` (`"1"`–`"5"`) | Nhập `"5"` → in `"Tạm biệt!"` và kết thúc vòng lặp | **Bẫy 5** (menu chính nhập khác `"1"`–`"5"`): `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` rồi quay lại menu |

## 2. Luồng chương trình

1. Khởi tạo `drivers = make_drivers()` (6 tài xế mẫu) và đặt mặc định `strategy = 2`.
2. Lặp vô hạn `while True`:
   - Gọi `show_menu()` in menu chính (1–5).
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: đọc `k_text`, gọi `nearest_v1` hoặc `nearest_v2` tùy `strategy`; nếu hợp lệ thì in chuỗi kết quả; nếu bắt được `ValueError` thì in `"Lỗi: <thông báo>"`.
   - Nếu `choice == "2"`: đọc `code` và `distance_text`, gọi `add_driver`; nếu hợp lệ in `"Đã thêm <mã>"`; nếu `ValueError` thì in `"Lỗi: <thông báo>"`.
   - Nếu `choice == "3"`: in menu phụ, đọc `sub_choice`; nếu là `"1"` hoặc `"2"` thì cập nhật `strategy` và in thông báo; ngược lại in `"Lỗi: Giải pháp phải là 1 hoặc 2"`.
   - Nếu `choice == "4"`: gọi `benchmark()` và in bảng kết quả theo từng dòng `n | ms_v1 | ms_v2`.
   - Nếu `choice == "5"`: in `"Tạm biệt!"` và `break`.
   - Ngược lại: in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Danh sách mẫu 6 tài xế: `[("AH201", 1800), ("AH202", 650), ("AH203", 3200), ("AH204", 650), ("AH205", 120), ("AH206", 940)]`, tìm `k = 3`.

### Giải pháp 1 (`nearest_v1`): Sắp xếp chọn (Selection Sort) toàn bộ bản sao

- **Ý tưởng:** Tạo bản sao `copied` của `drivers` để không làm thay đổi dữ liệu gốc, sắp xếp toàn bộ `copied` tăng dần theo cặp `(khoảng cách, mã)` bằng Selection Sort, rồi cắt lấy `k` phần tử đầu tiên `copied[:k]`.
- **Hình danh sách `copied` sau từng bước chọn `i`:**
  - Ban đầu: `[AH201:1800, AH202:650, AH203:3200, AH204:650, AH205:120, AH206:940]`
  - Bước `i = 0` (chọn nhỏ nhất `AH205:120` đổi với `i=0`): `[**AH205:120**, AH202:650, AH203:3200, AH204:650, AH201:1800, AH206:940]`
  - Bước `i = 1` (nhỏ nhất đoạn còn lại là `AH202:650`, giữ nguyên): `[**AH205:120, AH202:650**, AH203:3200, AH204:650, AH201:1800, AH206:940]`
  - Bước `i = 2` (chọn `AH204:650` đổi với `AH203:3200`): `[**AH205:120, AH202:650, AH204:650**, AH203:3200, AH201:1800, AH206:940]`
  - Bước `i = 3` (chọn `AH206:940` đổi với `AH203:3200`): `[**AH205:120, AH202:650, AH204:650, AH206:940**, AH201:1800, AH203:3200]`
  - Bước `i = 4` (chọn `AH201:1800` đổi với `AH203:3200`): `[**AH205:120, AH202:650, AH204:650, AH206:940, AH201:1800, AH203:3200**]`
  - Lấy `copied[:3]` → `[["AH205", 120], ["AH202", 650], ["AH204", 650]]`.
- **Mã giả:**

```text
HÀM nearest_v1(drivers, k_text):
    k ← check_k(drivers, k_text)
    copied ← sao chép từng phần tử của drivers
    VỚI i TỪ 0 ĐẾN len(copied) - 2:
        best_idx ← i
        VỚI j TỪ i + 1 ĐẾN len(copied) - 1:
            NẾU copied[j] gần hơn copied[best_idx] (theo khoảng cách, rồi mã):
                best_idx ← j
        ĐỔI CHỖ copied[i], copied[best_idx]
    TRẢ VỀ copied[0 : k]
```

### Giải pháp 2 (`nearest_v2`): Duy trì danh sách `top` tối đa `k` phần tử

- **Ý tưởng:** Không sắp xếp cả danh sách mà chỉ duy trì một danh sách `top` (kích thước tối đa `k`) luôn có thứ tự tăng dần theo `(khoảng cách, mã)`. Duyệt từng tài xế: nếu `top` đã đủ `k` và tài xế hiện tại không gần hơn phần tử cuối `top[-1]` thì bỏ qua ngay; ngược lại chèn bản sao vào đúng vị trí trong `top` và bỏ phần tử thừa ở cuối nếu vượt quá `k`.
- **Hình danh sách `top` sau mỗi tài xế (`k = 3`):**
  1. Xét `AH201 (1800)`: `top = [AH201:1800]`
  2. Xét `AH202 (650)`: `top = [AH202:650, AH201:1800]`
  3. Xét `AH203 (3200)`: `top = [AH202:650, AH201:1800, AH203:3200]`
  4. Xét `AH204 (650)`: gần hơn `AH203:3200`, chèn sau `AH202:650`, loại cuối → `top = [AH202:650, AH204:650, AH201:1800]`
  5. Xét `AH205 (120)`: gần hơn `AH201:1800`, chèn đầu, loại cuối → `top = [AH205:120, AH202:650, AH204:650]`
  6. Xét `AH206 (940)`: `940 > 650` (không gần hơn `top[-1]`), bỏ qua → `top = [AH205:120, AH202:650, AH204:650]`
- **Mã giả:**

```text
HÀM nearest_v2(drivers, k_text):
    k ← check_k(drivers, k_text)
    top ← []
    VỚI MỖI driver TRONG drivers:
        NẾU len(top) == k VÀ KHÔNG (driver gần hơn top[-1]):
            TIẾP TỤC
        pos ← vị trí thích hợp để chèn driver vào top giữ thứ tự tăng dần
        CHÈN bản sao của driver vào top tại pos
        NẾU len(top) > k:
            XÓA phần tử cuối của top
    TRẢ VỀ top
```

## 4. Số phép so sánh theo n và k

- **Giải pháp 1 (Selection Sort):** Luôn duyệt hết tất cả các cặp $(i, j)$ với $0 \le i < j < n$, nên số phép so sánh cố định là:
  $$\frac{n(n - 1)}{2} \in \Theta(n^2)$$
  (không phụ thuộc vào $k$ hay dữ liệu đầu vào).
- **Giải pháp 2 (Duy trì `top` kích thước $k$):**
  - **Trường hợp tốt nhất** (ví dụ $k$ phần tử đầu đã là $k$ nhỏ nhất): mỗi phần tử trong $n - k$ phần tử sau chỉ so sánh đúng $1$ lần với `top[-1]` rồi bị bỏ qua $\approx n - k$ phép (cộng $\le \frac{k^2}{2}$ phép cho $k$ phần tử đầu), tổng khoảng $O(n)$.
  - **Trường hợp xấu nhất** (danh sách giảm dần, mọi tài xế mới đều lọt vào `top`): mỗi tài xế cần $1$ phép kiểm tra `top[-1]` và tối đa $k$ phép dịch chuyển để chèn vào `top`, tổng số phép so sánh tối đa khoảng $n \cdot k \in O(n \cdot k)$. Vì bài toán giới hạn $k \le 10$, độ phức tạp thời gian chỉ là $O(n)$.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`nearest_v1`) | Giải pháp 2 (`nearest_v2`) |
|---|---|---|
| Thời gian (Big-O) | $O(n^2)$ | $O(n \cdot k)$ — với $k \le 10$ là $O(n)$ |
| Bộ nhớ phụ (Big-O) | $O(n)$ (sao chép toàn bộ `drivers`) | $O(k)$ (chỉ lưu tối đa `k` phần tử trong `top`) |
| Kết quả đo (`k = 5`) | `n=1000`: **49.8 ms**<br>`n=2000`: **211.8 ms**<br>`n=4000`: **817.2 ms** | `n=1000`: **0.2 ms**<br>`n=2000`: **0.2 ms**<br>`n=4000`: **0.7 ms** |
| Dễ đọc, dễ bảo trì | Đơn giản, quen thuộc (Selection Sort) | Ngắn gọn, logic chèn `top` kích thước `k` dễ hiểu và dễ bảo trì |
| Phù hợp với bối cảnh | Không phù hợp: với hàng chục nghìn tài xế và hàng trăm đơn/phút, $O(n^2)$ quá chậm | Rất phù hợp: xử lý 50.000 tài xế trong `< 1` giây, không tốn RAM sao chép cả danh sách |

Phiên bản Python, máy đo: **Python 3.14.5**, **Windows 11 (AMD64)**, CPU **Intel64 Family 6 Model 154 Stepping 3, GenuineIntel**.

## 6. Lựa chọn

- **Chọn Giải pháp 2 (`nearest_v2`)** làm giải pháp mặc định khi khởi động chương trình. Với ngữ cảnh thực tế của Ahamove ($k \in [1, 10]$ rất nhỏ so với $n$ hàng chục nghìn tài xế), Giải pháp 2 nhanh hơn hàng trăm đến hàng nghìn lần (`0.7 ms` so với `817.2 ms` ở `n = 4.000`) và chỉ tốn bộ nhớ phụ $O(k)$.
- **Khi nào giải pháp sắp xếp cả danh sách lại hợp hơn?** Khi **$k$ lớn gần bằng $n$** (ví dụ cần lấy 80–100% danh sách tài xế, tức $k \approx n$): lúc đó chi phí chèn của Giải pháp 2 trở thành $O(n \cdot k) \approx O(n^2)$, không còn lợi thế (và chậm hơn các thuật toán sắp xếp $O(n \log n)$); hoặc khi cần sắp xếp danh sách một lần để phục vụ nhiều truy vấn lấy top khác nhau liên tiếp mà danh sách ít thay đổi.
