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

    
    user_message = "你好，請自我介紹一下。"
    print(f"\n[USER]: {user_message}")
    
    response = llm.invoke(user_message)

    
    print(f"\n[AI]: {response.content}")

if __name__ == "__main__":
    main()
