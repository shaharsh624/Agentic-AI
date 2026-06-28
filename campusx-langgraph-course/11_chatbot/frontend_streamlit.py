import streamlit as st
from backend_langgraph import chatbot
from langchain.messages import HumanMessage, AIMessage
import uuid


# Utility Functions
def generate_threadid():
    return uuid.uuid4()


def reset_chat():
    thread_id = generate_threadid()
    st.session_state["thread_id"] = thread_id
    st.session_state["message_history"] = []
    add_chat_threads(st.session_state["thread_id"])


def add_chat_threads(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)


def load_thread(thread_id):
    config = {"configurable": {"thread_id": thread_id}}
    st.session_state["thread_id"] = thread_id

    chatbot_values = chatbot.get_state(config).values
    messages = []
    if "messages" in chatbot_values:
        messages_temp = chatbot_values["messages"]
        for msg_tmp in messages_temp:
            if isinstance(msg_tmp, HumanMessage):
                role = "user"
            elif isinstance(msg_tmp, AIMessage):
                role = "assistant"
            else:
                role = "unknown"
            messages.append({"role": role, "message": msg_tmp.content})
    st.session_state["message_history"] = messages


# Session Setup
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_threadid()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = []


add_chat_threads(st.session_state["thread_id"])

# Sidebar UI
st.sidebar.title("Langgraph Chatbot")
if st.sidebar.button("New Chat"):
    reset_chat()
st.sidebar.header("My Convos")

for thread_id in st.session_state["chat_threads"][::-1]:
    is_active = thread_id == st.session_state["thread_id"]
    label = f"🟢 {thread_id}" if is_active else str(thread_id)
    if st.sidebar.button(label, key=str(thread_id)):
        load_thread(thread_id)
        st.rerun()

# Main UI
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.text(message["message"])

user_input = st.chat_input("Type here")

if user_input:

    st.session_state["message_history"].append({"role": "user", "message": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {"configurable": {"thread_id": st.session_state["thread_id"]}}

    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            )
        )

        st.session_state["message_history"].append(
            {"role": "assistant", "message": ai_message}
        )
