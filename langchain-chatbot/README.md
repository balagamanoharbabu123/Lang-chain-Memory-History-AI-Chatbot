# Chatbot with Message History using LangChain

A beginner-friendly chatbot that **remembers the conversation**.
Built with **LangChain**, **Groq (free LLM API)** and **Streamlit**.

## 1. Problem
LLMs have no memory. If you say "My name is Manohar" and then ask "What is my name?",
a plain LLM call cannot answer. This project adds memory using LangChain's message history.

## 2. How memory works (explain this in interviews)
1. User sends a question.
2. LangChain loads the old messages for that `session_id` from the store.
3. Prompt = system message + old messages + new question.
4. The LLM answers using all of that context.
5. LangChain saves the new question and answer back into the store.

```
User question ─► [System prompt + History + Question] ─► LLM ─► Answer
                          ▲                                     │
                          └──────── save question + answer ◄────┘
```

## 3. Project structure
```
langchain-chatbot/
├── chatbot_core.py    # LangChain logic (model, prompt, memory)
├── chatbot_cli.py     # terminal version
├── app.py             # Streamlit web version
├── requirements.txt   # libraries
├── .env.example       # template for your API key
├── .gitignore         # keeps .env out of GitHub
└── README.md
```

## 4. Setup in VS Code

**Step 1 - Get a free Groq API key:** https://console.groq.com/keys

**Step 2 - Open the folder:** VS Code → File → Open Folder → `langchain-chatbot`

**Step 3 - Create a virtual environment** (VS Code terminal: Ctrl + `)
```
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux
```
If VS Code asks to select an interpreter, choose the one inside `venv`.

**Step 4 - Install libraries**
```
pip install -r requirements.txt
```

**Step 5 - Add your key:** copy `.env.example` to a new file named `.env` and paste your key.
```
GROQ_API_KEY=gsk_xxxxxxxxxxxx
```

**Step 6 - Run**
```
python chatbot_cli.py          # terminal version
streamlit run app.py           # web version (opens in browser)
```

## 5. Test that memory works
```
You: Hi, my name is Manohar and I am learning data analytics.
You: What is my name?
You: What am I learning?
```
The bot should answer all three correctly. Click **New chat** in the web app and ask
"What is my name?" again - it will not know, because a new `session_id` means a new memory.

## 6. Key concepts
| Concept | Meaning |
|---|---|
| `ChatGroq` | The LLM we call through Groq's API |
| `ChatPromptTemplate` | A prompt with placeholders |
| `MessagesPlaceholder` | The slot where old messages are inserted |
| `InMemoryChatMessageHistory` | Stores messages in RAM (lost when the app closes) |
| `RunnableWithMessageHistory` | Wrapper that loads/saves history automatically |
| `session_id` | One id per conversation; keeps chats separate |
| `\|` (pipe) | Sends the output of one step into the next |

## 7. Common errors
| Error | Fix |
|---|---|
| `GROQ_API_KEY not found` | Make sure the file is named `.env` (not `.env.txt`) and is in the project folder |
| `ModuleNotFoundError` | Activate venv, then `pip install -r requirements.txt` |
| `model_decommissioned` / model not found | Set `GROQ_MODEL` in `.env` to a current model from console.groq.com/docs/models |
| `streamlit` not recognized | Activate venv first |

## 8. Interview questions
**Why do chatbots need message history?** LLMs are stateless, so we resend earlier messages each time.

**What is `session_id` for?** It keeps each user's/chat's history separate.

**Limitation of this project?** History is in RAM, so it is lost on restart, and very long chats can exceed the model's context limit.

**How would you improve it?**
- Save history in SQLite (`SQLChatMessageHistory`) so it survives restarts
- Trim old messages with `trim_messages` to stay under the token limit
- Let the user choose the system prompt (e.g. "act as a SQL tutor")
- Deploy on Streamlit Community Cloud

## 9. Tech stack
Python · LangChain · Groq API · Streamlit · python-dotenv
