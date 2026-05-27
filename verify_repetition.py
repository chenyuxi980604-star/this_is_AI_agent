
import itertools

def brute_force_repetition(n, k):
    """
    使用暴力列舉法計算重複組合。
    生成所有可能的分配方案，使得每個籃子的數量總和為 n。
    """
    # 生成所有長度為 k，元素總和為 n 的非負整數序列
    # 這裡使用 itertools.product 配合過濾條件來模擬
    count = 0
    # 為了避免範圍過大，我們限制範圍在 0 到 n 之間
    for p in itertools_product_range(n, k):
        if sum(p) == n:
            count += 1
    return count

def itertools_product_range(n, k):
    # 生成所有可能的組合（包含 0 到 n）
    # 注意：這在 n, k 較大時會非常慢，僅用於小規模驗證
    return itertools.product(range(n + 1), repeat=k)

def formula_repetition(n, k):
    """
    使用公式計算: C(n + k - 1, k - 1)
    """
    import math
    if k == 0: return 0
    return math.comb(n + k - 1, k - 1)

# 測試案例
test_cases = [
    (3, 2),  # n=3, k=2
    (4, 3),  # n=4, k=3
    (5, 2),  # n=5, k=2
]

print(f"{'n':<5} | {'k':<5} | {'Brute Force':<12} | {'Formula':<10} | {'Result'}")
print("-" * 50)

for n, k in test_cases:
    bf_result = brute_force_repetition(n, k)
    f_result = formula_repetition(n, k)
    status = "✅ Match" if bf_result == f_result else "❌ Mismatch"
    print(f"{n:<5} | {k:<5} | {bf_result:<12} | {f_result:<10} | {status}")

