
def successor(n):
    """定義後繼數函數 S(n) = n + 1"""
    return n + 1

def peano_add(a, b):
    """
    根據皮亞諾公理定義加法:
    1. a + 0 = a
    2. a + S(b) = S(a + b)
    """
    if b == 0:
        return a
    else:
        # 這裡的 b-1 模擬了從 S(b) 降階到 b 的過程
        return successor(peano_add(a, b - 1))

# 定義基礎數字
zero = 0
one = successor(zero)  # 1 = S(0)
two = successor(one)   # 2 = S(1)

# 執行證明任務: 計算 1 + 1
result = peano_add(one, one)

print(f"Step 1: Define 1 as S(0) -> {one}")
print(f"Step 2: Define 2 as S(1) -> {two}")
print(f"Step 3: Calculate 1 + 1 using Peano addition...")
print(f"Result of 1 + 1 = {result}")

# 驗證結果是否等於 2
if result == two:
    print("✅ Proof Successful: 1 + 1 = 2")
else:
    print("❌ Proof Failed!")
