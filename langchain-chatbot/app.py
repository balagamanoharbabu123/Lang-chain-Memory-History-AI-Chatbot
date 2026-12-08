"""
app.py
------
Streamlit web app. Every question you ask is saved in the sidebar history.
Click a question to open the chat it belongs to.

    streamlit run app.py
"""

import uuid

import streamlit as st

from chatbot_core import ask_stream, build_chatbot

st.set_page_config(page_title="Manohar's Chatbot", page_icon="💬")
st.title("💬 Manohar's Chatbot")
st.caption("Built by Manu using LangChain + Groq + Streamlit")

# st.session_state survives Streamlit reruns (the script reruns on every click)
if "store" not in st.session_state:
    st.session_state.store = {}                      # session_id -> LangChain history
    st.session_state.questions = []                  # list of (session_id, question)
    st.session_state.session_id = str(uuid.uuid4())  # the chat that is open now

try:
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = build_chatbot(st.session_state.store)
except ValueError as error:
    st.error(str(error))
    st.stop()

store = st.session_state.store
questions = st.session_state.questions
session_id = st.session_state.session_id

# ---------------- Sidebar ----------------
with st.sidebar:
    if st.button("➕ New chat", use_container_width=True):
        # A new session_id = a brand new, empty memory
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()

    st.subheader("Chat history")
    if not questions:
        st.caption("No questions yet. Send a message to start.")

    # Newest question on top. Questions of the open chat are highlighted.
    for i, (sid, q) in reversed(list(enumerate(questions))):
        label = q[:28] + ("..." if len(q) > 28 else "")
        if st.button(
            label,
            key=f"q-{i}",
            use_container_width=True,
            type="primary" if sid == session_id else "secondary",
        ):
            st.session_state.session_id = sid  # open the chat of that question
            st.rerun()

# ---------------- Show messages of the open chat ----------------
if session_id in store:
    for msg in store[session_id].messages:
        role = "user" if msg.type == "human" else "assistant"
        with st.chat_message(role):
            st.markdown(msg.content)

# ---------------- Handle a new question ----------------
question = st.chat_input("Type your message...")
if question:
    questions.append((session_id, question))  # save in sidebar history

    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        st.write_stream(ask_stream(st.session_state.chatbot, question, session_id))
    st.rerun()  # refresh so the sidebar shows the new question