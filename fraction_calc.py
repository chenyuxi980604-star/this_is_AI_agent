
from fractions import Fraction

def solve_fraction_addition():
    # 定義分數
    f1 = Fraction(1, 2)
    f2 = Fraction(1, 3)
    
    # 執行加法
    result = f1 + f2
    
    print(f"Fraction 1: {f1}")
    print(f"Fraction 2: {f2}")
    print(f"Calculation: {f1} + {f2} = {result}")
    
    # 顯示通分過程的邏輯說明
    # 1/2 + 1/3 = (1*3)/(2*3) + (1*2)/(3*2) = 3/6 + 2/6 = 5/6
    print(f"Common Denominator: 6")
    print(f"Step-by-step: {f1} (as 3/6) + {f2} (as 2/6) = 5/6")

if __name__ == "__main__":
    solve_fraction_addition()
