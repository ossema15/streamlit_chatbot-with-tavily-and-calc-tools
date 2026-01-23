from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

def main():
    load_dotenv()
    user_input=str(input("start the conversation:"))
    model=ChatGroq(model=("openai/gpt-oss-120b"),api_key=os.getenv("GROQ_API_KEY"),temperature=0.1)
    messages=[
        ("system","you are a helpful assistant"),
        ("user",user_input)
    ]
    response=model.invoke(messages)
    print(response.content)
if __name__=="__main__":
    main()