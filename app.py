import streamlit as st

from database import initialize_database
from agent import run_agent


# Page configuration
st.set_page_config(
    page_title="Production-Ready Secure AI Agent",
    page_icon="🔐",
    layout="centered"
)

# Initialize database
initialize_database()


# Page heading
st.title("🔐 Secure Customer Support AI Agent")

st.caption(
    "An AI agent demonstrating PII masking, "
    "input validation, output validation, and secure tool execution."
)


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.header("Security Features")

    st.markdown("""
    - PII detection and masking
    - Input validation
    - LLM output validation
    - Tool argument validation
    - Parameterized SQL queries
    """)

    st.divider()

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User input
user_input = st.chat_input("Ask your customer support question...")


if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Processing your request..."):
            response = run_agent(user_input)

        st.markdown(response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
