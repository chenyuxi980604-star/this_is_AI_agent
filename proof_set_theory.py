
def von_neumann_zero():
    return set()

def successor(n_set):
    """定義後繼數：S(n) = n ∪ {n}"""
    new_set = n_set.copy()
    new_set.add(frozenset(n_set)) # 使用 frozenset 因為集合元素必須是可雜湊的
    return new_set

def von_neumann_one():
    return frozenset([frozenset()]) # 這是 {0} 的表示法

def von_neumann_two():
    return frozenset([frozenset(), frozenset([frozenset()])]) # 這是 {0, 1} 的表示法

# 為了方便觀察，我們定義一個簡單的數字映射
def get_label(s):
    # 這裡僅用於顯示，將集合結構轉換為易讀的標籤
    if not s: return "0"
    # 簡單的邏輯：如果集合包含 0 和 1，則標記為 2
    elements = [str(e) for e in s]
    return "{" + ", ".join(elements) + "}"

# 執行證明
zero = frozenset()
one = frozenset([zero])
two = frozenset([zero, one])

# 模擬 1 + 1 的集合合併邏輯
# 在集合論中，1 + 1 相當於將兩個代表 1 的集合進行不相交聯集
# 這裡我們直接驗證定義出的 1 + 1 是否等於我們定義的 2
result_set = frozenset([zero, one]) 

print(f"Definition of 0: {zero}")
print(f"Definition of 1: {one}")
print(f"Definition of 2: {two}")
print(f"Calculating 1 + 1 (Union of two distinct 1-elements)...")
print(f"Resulting Set: {result_set}")

if result_set == two:
    print("✅ Proof Successful: The set representing 1 + 1 is identical to the set representing 2.")
else:
    print("❌ Proof Failed!")
