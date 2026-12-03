# Phân tích và thiết kế: số cách chọn hộp quà

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `choose_count_v1(n, k)` | `n: int`, `k: int` | `int` — số nguyên $C(n, k)$ với $0 \le k \le n$ (không qua số thực) | **Bẫy 1** ($k = 0$ hoặc $k = n$ với $n \ge 0$): `1`. **Bẫy 2** ($k < 0$, $k > n$, hoặc $n < 0$): `0`. **Bẫy 4–5** (`300 chọn 150`): số nguyên chính xác 89 chữ số trong `< 0,02s`, không `RecursionError`. |
| `choose_count_v2(n, k)` | `n: int`, `k: int` | `int` — cùng kết quả chính xác với `choose_count_v1(n, k)` | **Bẫy 1** ($k = 0$ hoặc $k = n$ với $n \ge 0$): `1`. **Bẫy 2** ($k < 0$, $k > n$, hoặc $n < 0$): `0`. **Bẫy 4–5** (`300 chọn 150`): số nguyên chính xác 89 chữ số trong `< 0,004s`, không `RecursionError`. |
| `prize_message(n, k)` | `n: int`, `k: int` | `str` — `"Có <số_cách> cách chọn <k> ô trong <n> ô."` (khi $0 < k \le n$) | **Bẫy 1** ($k = n > 0$): `"Có 1 cách chọn n ô trong n ô."`; riêng $k = 0$ rơi vào **Bẫy 3**. **Bẫy 2** ($k > n > 0$): `"Không đủ ô: cần chọn <k> ô nhưng chỉ có <n> ô."`. **Bẫy 3** ($n \le 0$ hoặc $k \le 0$): `"Dữ liệu trò chơi không hợp lệ."`. **Bẫy 4–5**: trả về chuỗi hợp lệ trong `< 2 giây`. |

## 2. Giải pháp 1 — Đệ quy có nhớ Pascal (`@lru_cache`)

**Ý tưởng:**  
Giữ công thức truy hồi Pascal $C(n, k) = C(n - 1, k - 1) + C(n - 1, k)$ (xét hộp cuối: chọn hoặc không chọn), nhưng gắn bộ nhớ đệm `@lru_cache(maxsize=None)` để mỗi cặp trạng thái `(n, k)` chỉ phải tính một lần thay vì lặp lại hàm mũ $O(2^n)$ như bản đệ quy gốc. Kết hợp tính đối xứng $k = \min(k, n - k)$ ở đầu hàm để thu hẹp nửa bảng trạng thái cần tính.

**Minh họa trên ví dụ ở mục 1 (`5 hộp chọn 2`):**  
Với $n = 5, k = 2$, $\min(2, 5 - 2) = 2$:
- $C(5, 2) = C(4, 1) + C(4, 2)$
- $C(4, 1) = C(3, 0) + C(3, 1) = 1 + (C(2, 0) + C(2, 1)) = 1 + (1 + 2) = 4$
- $C(4, 2) = C(3, 1) + C(3, 2) = 3_{\text{(từ cache)}} + (C(2, 1)_{\text{(từ cache)}} + C(2, 2)) = 3 + (2 + 1) = 6$
- Kết quả: $C(5, 2) = 4 + 6 = 10$ cách.

**Mã giả:**
```text
HÀM _pascal_memo(n, k) [có @lru_cache]:
    NẾU k == 0 HOẶC k == n:
        TRẢ VỀ 1
    TRẢ VỀ _pascal_memo(n - 1, k - 1) + _pascal_memo(n - 1, k)

HÀM choose_count_v1(n, k):
    NẾU n < 0 HOẶC k < 0 HOẶC k > n:
        TRẢ VỀ 0
    k <- min(k, n - k)
    NẾU k == 0:
        TRẢ VỀ 1
    TRẢ VỀ _pascal_memo(n, k)
```

**Ba câu hỏi kiểm tra (Lesson 01); độ sâu call stack lớn nhất:**
1. *Bài toán con có cùng dạng với bài toán ban đầu không?* Có — tính $C(n, k)$ quy về tính hai tổ hợp cùng dạng với kích thước nhỏ hơn là $C(n - 1, k - 1)$ và $C(n - 1, k)$.
2. *Trường hợp cơ sở (điểm dừng) là gì?* Khi $k = 0$ hoặc $k = n$ (trả về `1`), cùng kiểm tra biên $n < 0$, $k < 0$ hoặc $k > n$ ở lớp ngoài (trả về `0`).
3. *Mỗi bước đệ quy có tiến gần về trường hợp cơ sở và chắc chắn dừng không?* Có — mỗi lần gọi, tham số thứ nhất giảm đúng `1` ($n \to n - 1$) và luôn giữ $0 \le k \le n$, nên sau hữu hạn bước chắc chắn chạm $k = 0$ hoặc $k = n$.
- **Độ sâu call stack lớn nhất:** $n$ tầng (tối đa $n - 1$ bước giảm cho tới trường hợp cơ sở cộng 1 khung hàm `choose_count_v1`). Với `300 chọn 150`, độ sâu tối đa là `300` (< ngưỡng mặc định `1000` của Python nên không gây `RecursionError`).

## 3. Giải pháp 2 — Quy hoạch động 1 chiều (Tam giác Pascal bottom-up)

**Ý tưởng:**  
Thay vì gọi đệ quy từ trên xuống, ta dựng từng hàng của tam giác Pascal từ hàng `1` đến hàng `n` trên một mảng 1 chiều `dp` có độ dài $k' + 1$ (với $k' = \min(k, n - k)$). Ở mỗi hàng, cập nhật ngược chỉ số cột `col` từ `min(row, k')` về `1` theo công thức `dp[col] += dp[col - 1]` để tận dụng lại ngay giá trị của hàng trước mà không làm ghi đè dữ liệu cần đọc.

**Minh họa trên ví dụ ở mục 1 (`5 hộp chọn 2`):**  
Khởi tạo `dp = [1, 0, 0]` ($k' = \min(2, 3) = 2$):
- Hàng 1: `[1, 1, 0]`
- Hàng 2: `[1, 2, 1]`
- Hàng 3: `[1, 3, 3]`
- Hàng 4: `[1, 4, 6]`
- Hàng 5: `[1, 5, 10]` $\Rightarrow$ `dp[2] = 10` cách.

**Mã giả:**
```text
HÀM choose_count_v2(n, k):
    NẾU n < 0 HOẶC k < 0 HOẶC k > n:
        TRẢ VỀ 0
    k <- min(k, n - k)
    NẾU k == 0:
        TRẢ VỀ 1

    dp <- [1] + [0] * k
    CHO row TỪ 1 ĐẾN n:
        upper <- min(row, k)
        CHO col TỪ upper GIẢM VỀ 1:
            dp[col] <- dp[col] + dp[col - 1]
    TRẢ VỀ dp[k]
```

**Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:**  
Giải pháp 2 là thuật toán **lặp (bottom-up)**, không sử dụng đệ quy nên không có khung đệ quy chồng lên nhau; độ sâu call stack luôn là hằng số $O(1)$.

## 4. Đo thời gian và số lời gọi

Đo bằng `timeit.repeat(..., repeat=5, number=50)` (lấy giá trị nhỏ nhất chia `50` để ra thời gian trung bình 1 lần chạy mới; với Giải pháp 1, gọi `_pascal_memo.cache_clear()` trước mỗi lượt đo để phản ánh đúng chi phí tính mới, và dùng `_pascal_memo.cache_info()` để đếm `hits`/`misses`).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 (`hits + misses`) | Số ô tính GP2 (`dp[col]`) |
|---|---|---|---|---|
| `n = 16, k = 8` | `0.000031` | `0.000011` | `129` (`49` hits + `80` misses) | `100` |
| `n = 18, k = 9` | `0.000040` | `0.000014` | `163` (`64` hits + `99` misses) | `126` |
| `n = 20, k = 10` | `0.000050` | `0.000015` | `201` (`81` hits + `120` misses) | `155` |
| `n = 22, k = 11` | `0.000060` | `0.000019` | `243` (`100` hits + `143` misses) | `187` |
| `n = 40, k = 20` *(bổ sung)* | `0.000211` | `0.000057` | `801` (`361` hits + `440` misses) | `610` |
| `n = 300, k = 150` *(bổ sung)* | `0.009350` | `0.001738` | `45.001` (`22.201` hits + `22.800` misses) | `33.825` |

**Phiên bản Python và máy đo:**  
- Phiên bản Python: `Python 3.14.10`
- Hệ điều hành & phần cứng: `Linux-7.3.6-arch1-1-x86_64-with-glibc2.44`, CPU `AMD Ryzen 5 7520U with Radeon Graphics` (8 luồng).

## 5. So sánh

Đặt $k' = \min(k, n - k)$:

| Tiêu chí | Giải pháp 1 (`@lru_cache` Pascal) | Giải pháp 2 (QHĐ 1 chiều Pascal) |
|---|---|---|
| Thời gian (Big-O) | $O(n \cdot k')$ | $O(n \cdot k')$ |
| Bộ nhớ phụ, kể cả call stack (Big-O) | $O(n \cdot k')$ (bảng cache + stack sâu tối đa $n$) | $O(k')$ (chỉ 1 mảng `dp` cỡ $k' + 1$, stack $O(1)$) |
| Kết quả đo | Nhanh (`0.000060s` tại `22 chọn 11`; `0.009350s` tại `300 chọn 150`) | Nhanh hơn ~3–5 lần (`0.000019s` tại `22 chọn 11`; `0.001738s` tại `300 chọn 150`) |
| Dễ đọc, dễ bảo trì | Rất dễ đọc nhờ bám sát công thức Pascal, nhưng phụ thuộc trạng thái cache toàn cục và giới hạn đệ quy | Gọn, rõ ràng, hàm thuần túy không có trạng thái ẩn (`cache`), dễ kiểm soát bộ nhớ |
| Phù hợp với bối cảnh | Đáp ứng `< 2s` cho `n = 300`, nhưng tốn RAM hơn cho cache và có nguy cơ `RecursionError` nếu thiết bị rút gọn giới hạn stack nhỏ hoặc bản đồ vượt `1000` ô | Rất phù hợp cho Python rút gọn trên thiết bị người dùng: chỉ dùng phép cộng nguyên, tốn rất ít bộ nhớ $O(k')$, không bao giờ lỗi tràn stack |

**Giải pháp được chọn và lý do:**  
Chọn **Giải pháp 2 (`choose_count_v2`)** cho `prize_message(n, k)`. Dựa trên bảng so sánh 5 tiêu chí ở trên, hai giải pháp cùng đạt độ phức tạp thời gian $O(n \cdot k')$ và chỉ dùng phép cộng số nguyên lớn (tránh hoàn toàn sai số thực), nhưng Giải pháp 2 nhanh hơn khoảng `3–5 lần` trên kết quả đo thực tế (`0.001738s` so với `0.009350s` ở `300 chọn 150`), tiết kiệm bộ nhớ hơn một bậc ($O(k')$ so với $O(n \cdot k')$), không lưu cache toàn cục và không bị giới hạn độ sâu call stack trên thiết bị chạy Python rút gọn.

## 6. Chạy tay (`5 hộp chọn 2`)

### Cây lời gọi Giải pháp 1 (`_pascal_memo(5, 2)`)

Ký hiệu `[HIT]` là bài toán con bị lặp lại nhưng được `@lru_cache` trả về ngay mà không mở rộng nhánh con:

```text
_pascal_memo(5, 2) = 10
├── _pascal_memo(4, 1) = 4
│   ├── _pascal_memo(3, 0) = 1                 [base]
│   └── _pascal_memo(3, 1) = 3
│       ├── _pascal_memo(2, 0) = 1             [base]
│       └── _pascal_memo(2, 1) = 2
│           ├── _pascal_memo(1, 0) = 1         [base]
│           └── _pascal_memo(1, 1) = 1         [base]
└── _pascal_memo(4, 2) = 6
    ├── _pascal_memo(3, 1) = 3                 [HIT - lặp từ nhánh trái, trả ngay từ cache]
    └── _pascal_memo(3, 2) = 3
        ├── _pascal_memo(2, 1) = 2             [HIT - lặp từ nhánh trái, trả ngay từ cache]
        └── _pascal_memo(2, 2) = 1             [base]
```

### Bảng từng bước cho cả hai giải pháp (`n = 5, k = 2`)

| Bước | Giải pháp 1 (`_pascal_memo`) | Giải pháp 2 (`dp = [1, 0, 0]`) |
|---|---|---|
| 1 | Gọi `(5, 2)` $\to$ gọi `(4, 1)` $\to$ gọi `(3, 0)=1` và `(3, 1)` | `row = 1`: cập nhật `dp[1] = 1` $\to$ `[1, 1, 0]` (`1` ô) |
| 2 | `(3, 1)` gọi `(2, 0)=1` và `(2, 1)` $\to$ `(1, 0)=1`, `(1, 1)=1` $\Rightarrow (2, 1)=2$, $(3, 1)=3$, $(4, 1)=4$ | `row = 2`: `dp[2] = 1`, `dp[1] = 2` $\to$ `[1, 2, 1]` (`2` ô) |
| 3 | Nhánh phải `(4, 2)` gọi **`(3, 1)` [HIT = 3]** (bỏ qua mở rộng con) và gọi `(3, 2)` | `row = 3`: `dp[2] = 3`, `dp[1] = 3` $\to$ `[1, 3, 3]` (`2` ô) |
| 4 | `(3, 2)` gọi **`(2, 1)` [HIT = 2]** (bỏ qua mở rộng con) và `(2, 2)=1` $\Rightarrow (3, 2)=3$, $(4, 2)=6$ | `row = 4`: `dp[2] = 6`, `dp[1] = 4` $\to$ `[1, 4, 6]` (`2` ô) |
| 5 | Kết thúc `(5, 2) = 4 + 6 = 10` | `row = 5`: `dp[2] = 10`, `dp[1] = 5` $\to$ `[1, 5, 10]`, trả `dp[2] = 10` (`2` ô) |

**Bài toán con bị tính lặp lại; tổng số lời gọi:**  
- **Giải pháp 1:** Có **2** bài toán con bị gặp lại là **`C(3, 1)`** và **`C(2, 1)`**. Nhờ `@lru_cache`, cả hai đều trả ngay kết quả từ bộ nhớ đệm (`2` cache hits), nên tổng số lời gọi `_pascal_memo` chỉ còn **`13` lời gọi** (`11` lần tính mới + `2` lần lấy từ cache; nếu không có cache như đệ quy thuần sẽ phải gọi tới `19` lần).  
- **Giải pháp 2:** Không có lời gọi đệ quy và không tính lặp lại bài toán con; tổng cộng cập nhật đúng **`9` ô** `dp[col]` (`1 + 2 + 2 + 2 + 2`).
