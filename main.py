import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
load_dotenv()


def main():
    API_KEY = os.getenv("OPENAI_API_KEY")
    agent_name="gpt-oss-20b"
    welcome_message=f"Welcome to the AI Agent {agent_name}!!"
    print(API_KEY)    
    print(welcome_message)

if __name__ == "__main__":
    main()
