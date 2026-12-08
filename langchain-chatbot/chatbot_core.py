"""
chatbot_core.py
---------------
The "brain" of our chatbot. Both the terminal app and the Streamlit app use this file.

Big idea:
    An LLM has NO memory. Every call is brand new.
    To make it "remember", we send the earlier messages again with every new question.
    LangChain does this for us with RunnableWithMessageHistory.
"""

import os

from dotenv import load_dotenv
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_groq import ChatGroq

# Reads GROQ_API_KEY (and optional GROQ_MODEL) from the .env file
load_dotenv()

SYSTEM_PROMPT = (
    "You are a friendly and helpful AI assistant. "
    "Explain things in simple words. "
    "Use the earlier messages of this conversation to answer follow-up questions."
)


def build_chatbot(store: dict) -> RunnableWithMessageHistory:
    """
    Create a chatbot that remembers the conversation.

    store: a dictionary that holds one chat history per session_id.
           Example: {"session-1": <history>, "session-2": <history>}
    """
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError(
            "GROQ_API_KEY not found. Create a .env file (copy .env.example) "
            "and paste your key there."
        )

    # Step 1: the LLM (the model that writes answers)
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.7,
    )

    # Step 2: the prompt = system message + past messages + new question
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),  # old messages go here
            ("human", "{input}"),                           # new question goes here
        ]
    )

    # Step 3: chain = prompt -> llm  (the | symbol means "send output to next step")
    chain = prompt | llm

    # Step 4: a function that returns the history for a given session_id
    def get_session_history(session_id: str) -> BaseChatMessageHistory:
        if session_id not in store:
            store[session_id] = InMemoryChatMessageHistory()
        return store[session_id]

    # Step 5: wrap the chain so it automatically reads + saves history
    return RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="input",      # name of the new-question variable
        history_messages_key="history",  # name of the history variable
    )


def ask(chatbot: RunnableWithMessageHistory, question: str, session_id: str) -> str:
    """Send one question and return the full answer text."""
    response = chatbot.invoke(
        {"input": question},
        config={"configurable": {"session_id": session_id}},
    )
    return response.content


def ask_stream(chatbot: RunnableWithMessageHistory, question: str, session_id: str):
    """Send one question and yield the answer piece by piece (typing effect)."""
    for chunk in chatbot.stream(
        {"input": question},
        config={"configurable": {"session_id": session_id}},
    ):
        yield chunk.content
