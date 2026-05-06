import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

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
    messages = []
    
    while True:
        user_message = input("\n[USER]: ").strip()
        
        if user_message.lower() in ["exit", "quit", "bye", "結束"]:
            print("\n[AI]: 掰掰！下次見。")
            break
            
        if not user_message:
            continue

        human_message = HumanMessage(content=user_message)
        context_messages = [*messages, human_message]  

        
        reply_parts = []
        print("\n[AI]: ", end="", flush=True)
        for chunk in llm.stream(context_messages):
            if chunk.content:
                print(chunk.content, end="", flush=True)
                reply_parts.append(chunk.content)
        
        print()


        assistant_text = "".join(reply_parts)
        assistant_message = AIMessage(content=assistant_text)

        messages.append(human_message)
        messages.append(assistant_message)

if __name__ == "__main__":
    main()
