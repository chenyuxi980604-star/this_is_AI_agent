import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def main():

    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        print("[ERROR] 找不到 API_KEY。請確認 .env 檔案或系統環境變數已設定。")
        return
    else:
        print("================= API_KEY 已設定 =================")
    
    base_url = os.getenv("BASE_URL")
    model = os.getenv("MODEL")
    

    llm = ChatOpenAI(
        model=model,
        temperature=0.5,
        base_url=base_url,
        api_key=API_KEY
    )

    
    while True:
        user_message = input("\n[USER]: ").strip()
        
        # 若使用者輸入為結束指令，印一句告別並 break 離開迴圈
        if user_message.lower() in ["exit", "quit", "bye", "結束"]:
            print("\n[AI]: 掰掰！下次見。")
            break
            
        # 若使用者只送空白，不呼叫 API，continue 進下一輪
        if not user_message:
            continue
            
        # 否則使用 invoke 函式帶入使用者訊息執行取得回應訊息
        response = llm.invoke(user_message)
        print(f"\n[AI]: {response.content}")


if __name__ == "__main__":
    main()
