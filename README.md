# AI Agent Assistant with Short-Term Memory

A Streamlit chatbot built with LangChain and `openai/gpt-oss-120b` (served by Groq). It can search the web with Tavily, do arithmetic and follow the context of the current conversation.

## Features

- **Web search:** returns the top Tavily result with its source link.
- **Calculator:** handles `+ - * / **`, decimals and parentheses (`x` and `×` also work).
- **Short-term memory:** the chat history is sent to the model on every turn. It lives in the Streamlit session and is lost when the session ends.
- **Clear history:** a sidebar button resets the conversation.

## Requirements

- Python 3.11 (the version the project was developed with)
- A [Groq API key](https://console.groq.com/keys)
- A [Tavily API key](https://app.tavily.com)

## Installation

```bash
git clone https://github.com/ossema15/streamlit_chatbot-with-tavily-and-calc-tools.git
cd streamlit_chatbot-with-tavily-and-calc-tools
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_key
tavilyclient=your_tavily_key
```

The Tavily variable is named `tavilyclient` because that is what `agent1.py` reads. Never commit this file.

## Usage

```bash
streamlit run agent1.py
```

Then open http://localhost:8501. Try `What is (125 * 8) / 4?` or `Search for the latest LangChain release`.

## How it works

1. The app builds a message list from the system prompt, the chat history and your new message.
2. The model either answers directly or requests a tool.
3. If it requests a tool, the app runs it and shows the result as the reply.

## Project structure

```
agent1.py        # App: tools, model, memory and UI
requirements.txt # Python dependencies
.env             # Your API keys (local only)
```

## Known limitations

- Tool results are not sent back to the model, so they are shown as is rather than summarized.
- Web search uses your raw message, not the query chosen by the model, so follow-ups such as "search for that" work poorly.
- Replies are capped at 500 tokens.
- The calculator uses `eval` on filtered input. A very large exponent can freeze the app, so do not expose it publicly as is.
