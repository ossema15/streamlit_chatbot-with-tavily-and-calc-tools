from langchain_groq import ChatGroq
from langchain.tools import tool
from dotenv import load_dotenv
import os
import re

@tool("calculator", description="Performs arithmetic calculations.")
def calc(expression: str) -> str:
    cleaned = expression.replace("x", "*").replace("×", "*")
    cleaned = re.sub(r"[^0-9\.\+\-\*\/\(\)]", "", cleaned)
    return str(eval(cleaned))

def main():
    load_dotenv()

    base_llm = ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1
    )

    llm = base_llm.bind_tools([calc])

    user_input = input("start the conversation: ")

    messages = [
        ("system", "You must use the calculator tool for math."),
        ("user", user_input)
    ]

    response = llm.invoke(messages)

    if response.tool_calls:
        tool_call = response.tool_calls[0]
        result = calc.invoke(tool_call["args"])
        print("AI:", result)
    else:
        print("AI:", response.content)

if __name__ == "__main__":
    main()
def zbei():
    print("ya3tk asba ")