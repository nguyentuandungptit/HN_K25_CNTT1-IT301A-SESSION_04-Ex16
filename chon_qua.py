"""Đếm số cách chọn ô quà trong trò chơi "Mở hộp may mắn" của ví MoMo."""


from functools import lru_cache


@lru_cache(maxsize=None)
def _pascal_memo(n, k):
    """Tính C(n, k) bằng đệ quy Pascal có nhớ cho 0 <= k <= n."""
    if k == 0 or k == n:
        return 1
    return _pascal_memo(n - 1, k - 1) + _pascal_memo(n - 1, k)


def choose_count_v1(n, k):
    """Đếm số cách chọn k ô trong n ô bằng đệ quy Pascal có nhớ (@lru_cache).

    Ý tưởng: áp dụng công thức C(n, k) = C(n - 1, k - 1) + C(n - 1, k) kèm lưu
    kết quả các bài toán con để mỗi cặp (n, k) chỉ tính một lần, kết hợp tối ưu
    đối xứng k = min(k, n - k).
    Độ phức tạp: thời gian O(n * min(k, n - k)), bộ nhớ và call stack O(n * min(k, n - k)).
    """
    if n < 0 or k < 0 or k > n:
        return 0
    k = min(k, n - k)
    if k == 0:
        return 1
    return _pascal_memo(n, k)


def choose_count_v2(n, k):
    """Đếm số cách chọn k ô trong n ô bằng quy hoạch động 1 chiều (Pascal bottom-up).

    Ý tưởng: xây dựng từng hàng tam giác Pascal từ dưới lên trên mảng 1 chiều dp
    cỡ min(k, n - k) + 1, cập nhật ngược từ phải sang trái để tái sử dụng hàng trước.
    Độ phức tạp: thời gian O(n * min(k, n - k)), bộ nhớ phụ O(min(k, n - k)), không đệ quy.
    """
    if n < 0 or k < 0 or k > n:
        return 0
    k = min(k, n - k)
    if k == 0:
        return 1

    dp = [1] + [0] * k
    for row in range(1, n + 1):
        upper = min(row, k)
        for col in range(upper, 0, -1):
            dp[col] += dp[col - 1]
    return dp[k]


def prize_message(n, k):
    """Thông báo trên màn hình trò chơi, dùng giải pháp quy hoạch động 1 chiều (v2).

    Độ phức tạp: thời gian O(n * min(k, n - k)), bộ nhớ phụ O(min(k, n - k)).
    """
    if n <= 0 or k <= 0:
        return "Dữ liệu trò chơi không hợp lệ."
    if k > n:
        return f"Không đủ ô: cần chọn {k} ô nhưng chỉ có {n} ô."
    return f"Có {choose_count_v2(n, k)} cách chọn {k} ô trong {n} ô."


if __name__ == "__main__":
    print(prize_message(5, 2))
    print(prize_message(10, 10))
    print(prize_message(4, 6))
    print(prize_message(0, 1))
    print(prize_message(40, 20))
    print(prize_message(60, 30))
