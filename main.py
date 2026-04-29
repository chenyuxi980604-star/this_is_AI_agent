import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv



def main():
    agent_name="OpenAI_GPT_OSS_20B"
    welcome_message=f"Welcome to the AI Agent {agent_name}!!"   
    print(welcome_message)

if __name__ == "__main__":
    load_dotenv()
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        print("[ERROR] 找不到 OPENAI_API_KEY。請確認 .env 檔案或系統環境變數已設定。")
        exit()
    else:
        print("[OK] OPENAI_API_KEY 已設定")
    main()
