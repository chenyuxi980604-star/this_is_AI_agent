
import itertools

def logic_engine_verify():
    """
    使用邏輯引擎驗證命題的真值。
    我們將命題 P 定義為 (1 + 1 == 2)
    我們將驗證在所有可能的邏輯環境下，P 是否恆為 True。
    """
    
    # 定義我們的命題 P
    proposition_p = (1 + 1 == 2)
    
    # 在邏輯學中，我們要證明的是 P 是一個 Tautology (恆真式)
    # 我們建立一個真值表，檢查 P 在所有可能的布林輸入下的結果
    # 雖然 P 本身不依賴其他變數，但我們透過遍歷所有布林組合來模擬邏輯檢查
    
    print("--- Logic Engine Verification ---")
    print(f"Target Proposition P: (1 + 1 == 2) -> {proposition_p}")
    
    # 模擬邏輯環境的變數 (例如 A, B)
    variables = ['A', 'B']
    possible_values = [True, False]
    
    print(f"Checking all possible truth values for variables {variables}...")
    print("Truth Table for P (where P is independent of A and B):")
    print("A\t| B\t| P")
    print("---------------------------")
    
    all_true = True
    
    # 遍歷所有可能的真值組合 (True/False)
    for values in itertools.product(possible_values, repeat=len(variables)):
        # 建立當前環境的映射
        env = dict(zip(variables, values))
        
        # 檢查命題 P 在此環境下的真值 (因為 P 不依賴 A, B，所以 P 始終不變)
        current_p_value = proposition_p
        
        # 輸出真值表列
        row = "\t| ".join([str(v) for v in values])
        print(f"{row}\t| {current_p_value}")
        
        # 如果有任何一個環境下 P 為 False，則證明失敗
        if not current_p_value:
            all_true = False
            
    print("---------------------------")
    if all_true:
        print("✅ Proof Successful: The proposition P is a Tautology (Always True).")
    else:
        print("❌ Proof Failed: The proposition P is not a Tautology.")

if __name__ == "__main__":
    logic_engine_verify()
