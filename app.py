import streamlit as st
from rag_engine import ask_rag
from ingest import ingest_documents

st.set_page_config(page_title="Enterprise RBAC RAG", page_icon="🔐", layout="wide")

USERS = {
    "alice@company.com": {"password": "123", "role": "employee", "name": "Alice (Employee)"},
    "bob@company.com": {"password": "123", "role": "hr", "name": "Bob (HR Manager)"},
    "carol@company.com": {"password": "123", "role": "finance", "name": "Carol (Finance Lead)"},
    "admin@company.com": {"password": "123", "role": "admin", "name": "Dave (Admin)"},
}

if "user" not in st.session_state:
    st.session_state.user = None
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.title("🔐 Access Control")
    if st.session_state.user is None:
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Sign In"):
            user = USERS.get(email)
            if user and user["password"] == password:
                st.session_state.user = {"email": email, **user}
                st.session_state.messages = []
                st.rerun()
            else:
                st.error("Invalid credentials.")
        st.caption("**Demo Accounts (pw: `123`):**\n- `alice@company.com` (Public)\n- `bob@company.com` (Public + HR)\n- `carol@company.com` (Public + Finance)\n- `admin@company.com` (All)")
    else:
        st.success(f"Logged in as: **{st.session_state.user['name']}**")
        st.info(f"Active Role: `{st.session_state.user['role'].upper()}`")
        if st.session_state.user["role"] == "admin":
            if st.button("🔄 Re-index Documents"):
                with st.spinner("Ingesting PDFs & spreadsheets..."):
                    ingest_documents()
                st.success("Knowledge base updated!")
        if st.button("Sign Out"):
            st.session_state.user = None
            st.session_state.messages = []
            st.rerun()

st.title("🏢 Enterprise Knowledge Assistant")
st.caption("Developed by: **Prathmesh Mante**")
if st.session_state.user is None:
    st.warning("Please sign in from the sidebar to access documents permitted for your role.")
    st.stop()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg and msg["sources"]:
            st.caption(f"Sources: {', '.join(msg['sources'])}")

if prompt := st.chat_input("Ask a question about company documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching authorized documents..."):
            answer, sources = ask_rag(prompt, st.session_state.user["role"])
            st.markdown(answer)
            if sources:
                st.caption(f"Sources: {', '.join(sources)}")

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})