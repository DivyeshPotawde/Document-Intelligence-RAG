
import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Document Intelligence RAG",
    page_icon="📄",
    layout="wide"
)

# Initialize chat history
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = None


def create_new_chat():
    chat_id = str(uuid.uuid4())

    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }

    st.session_state.current_chat = chat_id


# Sidebar
st.sidebar.title("💬 Chat History")

if st.sidebar.button("➕ New Chat", use_container_width=True):
    create_new_chat()
    st.rerun()

for chat_id, chat in st.session_state.chats.items():
    if st.sidebar.button(
        chat["title"],
        key=chat_id,
        use_container_width=True
    ):
        st.session_state.current_chat = chat_id
        st.rerun()

# Main application
st.title("📄 Document Intelligence RAG")
st.write("Upload PDFs and chat with your documents.")

st.divider()

# PDF Upload
st.subheader("📤 Upload Document")

uploaded_file = st.file_uploader(
    "Choose a PDF",
    type=["pdf"]
)

if st.button("Upload PDF"):
    if uploaded_file is None:
        st.warning("Please select a PDF.")
    else:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        }

        try:
            with st.spinner("Uploading document..."):
                response = requests.post(
                    f"{API_URL}/api/ingest",
                    files=files,
                    timeout=300
                )

            if response.status_code == 200:
                st.success(response.json()["message"])
            else:
                st.error(response.text)

        except requests.exceptions.RequestException as e:
            st.error(f"Backend connection failed: {e}")

st.divider()

# Chat section
st.subheader("💬 Chat with your Documents")

if st.session_state.current_chat is None:
    create_new_chat()

chat_id = st.session_state.current_chat
current_chat = st.session_state.chats[chat_id]

# Display previous messages
for message in current_chat["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

        if message.get("sources"):
            st.caption(f"Source Pages: {message['sources']}")

# Chat input
question = st.chat_input("Ask something about your PDFs...")

if question:
    current_chat["messages"].append({
        "role": "user",
        "content": question
    })

    if current_chat["title"] == "New Chat":
        current_chat["title"] = question[:30]

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Finding your answer..."):
                response = requests.post(
                    f"{API_URL}/api/query",
                    json={
                        "question": question,
                        "top_k": 3
                    },
                    timeout=120
                )

            if response.status_code == 200:
                result = response.json()
                answer = result["answer"]
                sources = result["sources"]

                st.write(answer)
                st.caption(f"Source Pages: {sources}")

                current_chat["messages"].append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            else:
                st.error(response.text)

        except requests.exceptions.RequestException as e:
            st.error(f"Backend connection failed: {e}")
