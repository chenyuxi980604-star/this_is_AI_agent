import sympy
from sympy import sympify, Rational, sqrt, simplify

def junior_high_calculator():
    print("="*30)
    print("   台灣國中數學計算機 (SymPy 版)")
    print("="*30)
    print("支援功能：")
    print("1. 分數運算 (例如輸入: 1/3 + 2/3)")
    print("2. 根號運算 (例如輸入: sqrt(8) -> 2*sqrt(2))")
    print("3. 次方運算 (例如輸入: 2**3 -> 8)")
    print("4. 括號優先順序 (例如輸入: (2+3)*4)")
    print("5. 輸入 'exit' 結束程式")
    print("-"*30)

    while True:
        user_input = input("\n請輸入數學算式: ").strip()

        if user_input.lower() == 'exit':
            print("程式已結束，再見！")
            break

        if not user_input:
            continue

        try:
            # 使用 sympify 將字串轉換為 SymPy 數學表達式
            # sympify 會自動處理分數、根號與括號
            expr = sympify(user_input)
            
            # 計算結果並簡化
            result = simplify(expr)

            # 輸出結果
            print(f"計算結果: {result}")
            
            # 如果結果是數字，嘗試顯示小數形式 (浮點數)
            if result.is_number:
                try:
                    float_val = float(result)
                    print(f"小數近似值: {float_val:.4f}")
                except:
                    pass

        except Exception as e:
            print(f"❌ 錯誤: 無法解析此算式。請檢查格式是否正確。")
            print(f"詳細錯誤訊息: {e}")

if __name__ == "__main__":
    junior_high_calculator()
