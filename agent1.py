from langchain_core.messages.tool import tool_call
from langchain_groq import ChatGroq
from langchain.tools import tool
from dotenv import load_dotenv
from tavily import TavilyClient
import os
import re
import streamlit as st

# Load environment variables
load_dotenv()

# Initialize Tavily client
tavily = TavilyClient(api_key=os.getenv("tavilyclient"))

# Define tools
@tool("search_the_web", description="use this tool to access the web")
def searchweb(user_input: str) -> str:
    """Use this tool to search the web and retrieve information based on the user query"""
    return tavily.search(user_input)

@tool("calculator", description="Performs arithmetic calculations.")
def calc(expression: str) -> str:
    """Performs arithmetic calculations on the given expression"""
    cleaned = expression.replace("x", "*").replace("×", "*")
    cleaned = re.sub(r"[^0-9\.\+\-\*\/\(\)]", "", cleaned)
    try:
        return str(eval(cleaned))
    except Exception as e:
        return f"Error: {str(e)}"

# Initialize LLM
@st.cache_resource
def get_llm():
    base_llm = ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1,
        max_tokens=500  # Increased for better responses with context
    )
    return base_llm.bind_tools([calc, searchweb])

def build_conversation_history():
    """Build conversation history from session state for STM"""
    messages = [
        ("system", """You are a personal assistant with memory of our conversation. Always use 
         the right tools after understanding the user query. If you are going to use the searchweb tool, 
         keep the information well formatted. Remember previous context in our conversation.""")
    ]
    
    # Add conversation history (STM)
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            messages.append(("user", msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(("assistant", msg["content"]))
    
    return messages

def process_agent_response(user_input, llm):
    """Process user input through the agent and return response with memory context"""
    
    # Build messages with full conversation history (this is the STM!)
    messages = build_conversation_history()
    
    # Add the current user input
    messages.append(("user", user_input))
    
    response = llm.invoke(messages)
    
    if response.tool_calls:
        results = []
        for tool_call_item in response.tool_calls:
            tool_name = tool_call_item["name"]
            
            if tool_name == "calculator":
                result = calc.invoke(tool_call_item["args"])
                expression = tool_call_item["args"].get("expression", "")
                results.append(f"**Calculation:** {expression} = {result}")
                
            elif tool_name == "search_the_web":
                result = searchweb.invoke(user_input)
                if result.get('results'):
                    content = result['results'][0]['content']
                    url = result['results'][0].get('url', '')
                    results.append(f"**Search Result:**\n\n{content}\n\n*Source: {url}*")
                else:
                    results.append("No search results found.")
        
        return "\n\n".join(results) if results else response.content
    else:
        return response.content

def main():
    # Page configuration
    st.set_page_config(
        page_title="AI Agent Assistant with Memory",
        page_icon="🤖",
        layout="wide"
    )
    
    # Header
    st.title("🤖 AI Agent Assistant with STM")
    st.markdown("### Your personal assistant with memory, web search and calculation capabilities")
    st.divider()
    
    # Initialize session state for chat history (this IS the short-term memory!)
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Sidebar with information
    with st.sidebar:
        st.header("About")
        st.info("""
        This AI agent can help you with:
        - 🔍 Web searches
        - 🧮 Mathematical calculations
        - 💬 General conversations
        - 🧠 **Remembers conversation context!**
        """)
        
        st.header("Memory Stats")
        st.metric("Messages in Memory", len(st.session_state.messages))
        
        st.header("Settings")
        if st.button("Clear Chat History & Memory", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.divider()
        st.caption("Powered by LangChain, Groq, and Tavily")
        st.caption("🧠 With Short-Term Memory (STM)")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if user_input := st.chat_input("Ask me anything..."):
        # Add user message to chat history (STM storage)
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    llm = get_llm()
                    response = process_agent_response(user_input, llm)
                    st.markdown(response)
                    
                    # Add assistant response to chat history (STM storage)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    error_message = f"An error occurred: {str(e)}"
                    st.error(error_message)
                    st.session_state.messages.append({"role": "assistant", "content": error_message})

if __name__ == "__main__":
    main()