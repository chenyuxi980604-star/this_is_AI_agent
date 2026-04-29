import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from colorama import Fore, Style, init

def print_colored(text, color_code):
    """印出帶有 ANSI 顏色的文字"""
    print(f"{color_code}{text}{Style.RESET_ALL}")

def main():
    agent_name="OpenAI_GPT_OSS_20B"
    welcome_message=f"Welcome to the AI Agent {agent_name}!!"   
    print_colored(welcome_message, Fore.LIGHTCYAN_EX + Style.BRIGHT)

if __name__ == "__main__":
    load_dotenv()
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        print_colored("[ERROR] 找不到 OPENAI_API_KEY。請確認 .env 檔案或系統環境變數已設定。", Fore.RED + Style.BRIGHT)
        exit()
    else:
        print_colored("[OK] OPENAI_API_KEY 已設定", Fore.LIGHTCYAN_EX + Style.BRIGHT)
    main()
