from langchain_core.messages.tool import tool_call
from langchain_groq import ChatGroq
from langchain.tools import tool
from dotenv import load_dotenv
from tavily import TavilyClient
import os
import re

def main():
    load_dotenv()
    user_input = input("start the conversation: ")
    tavily=TavilyClient(api_key=os.getenv("tavilyclient"))
    @tool("search_the_web",description="use this tool to access the web")
    def searchweb(user_input:str) -> str:
        """use this tool to search the web and retrieve the information based on the user query"""
        return tavily.search(user_input)

    @tool("calculator", description="Performs arithmetic calculations.")
    def calc(expression: str) -> str:
        cleaned = expression.replace("x", "*").replace("×", "*")
        cleaned = re.sub(r"[^0-9\.\+\-\*\/\(\)]", "", cleaned)
        return str(eval(cleaned))
    

    base_llm = ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1,
        max_tokens=150
    )

    llm = base_llm.bind_tools([calc,searchweb])

    messages = [
        ("system", """You are a personal assistant always use 
         the right tools after understanding the user query ,if you are going to use the searchweb tool keep the information well formatted  """),
        ("user", user_input)
    ]
    chat_history=["user",user_input]

    response = llm.invoke(messages)
    #print(response)
    if response.tool_calls:
        for tool_call in response.tool_calls:  # Loop through each tool call
            tool_name = tool_call["name"]
        
        if tool_name == "calculator":
            result = calc.invoke(tool_call["args"])
            print(tool_call["args"], "=", result)
            chat_history.append(result)
            with open("chathistory","w") as f:
                f.write(str(chat_history))
        elif tool_name == "search_the_web":
            result= searchweb.invoke(user_input)
            print(result['results'][0]['content'])
            chat_history.append(result['results'][0]['content'])
            with open("chathistory","w") as f:
                f.write(str(chat_history))
           
    else:
        print(response.content)
        chat_history.append(("AI:",response.content))
        with open("chathistory","w") as f:
            f.write(str(chat_history))
if __name__ == "__main__":
    main()
