import os
import streamlit as st

from agent import handle_request
from security import screen_request

st.set_page_config(
    page_title="IT Support Agent",
    page_icon="🖥️",
    layout="centered"
)

engine = os.getenv("IT_AGENT_ENGINE", "baseline")


@st.cache_resource
def load_model():
    from model_client import LocalModel
    return LocalModel()


model = load_model() if engine == "foundry" else None

st.title("IT Support Agent")
st.caption("Internal service desk prototype")

with st.sidebar:
    st.header("Service desk")

    st.write("Knowledge base: 15 IT policies")
    st.write("Engine:", engine)

    st.divider()

    st.subheader("Available services")
    st.markdown("""
    - IT policy questions
    - Service request creation
    - Ticket status tracking
    """)

    st.divider()

    st.subheader("Example commands")
    st.write("How do I reset my password?")
    st.write("create ticket: VPN connection failure")
    st.write("status DEMO-XXXXXXXX")

    st.caption("Replace XXXXXXXX with your actual ticket ID.")

    if st.button("Clear conversation"):
        st.session_state.messages = []

st.info(
    "Use fictional information only. "
    "Do not enter credentials or personal data."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

        if message.get("sources"):
            st.caption(
                "Sources: " + ", ".join(message["sources"])
            )

question = st.chat_input("How can IT support assist you?")

if question:
    action, warning = screen_request(question)

    displayed_question = (
        "[Sensitive request hidden]"
        if action == "blocked"
        else question
    )

    st.session_state.messages.append({
        "role": "user",
        "content": displayed_question
    })

    with st.chat_message("user"):
        st.write(displayed_question)

    result = handle_request(question, model)

    with st.chat_message("assistant"):
        st.write(result["response"])

        if result["sources"]:
            st.caption(
                "Sources: " + ", ".join(result["sources"])
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["response"],
        "sources": result["sources"]
    })