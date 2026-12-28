import os
from dotenv import load_dotenv
from groq import Groq
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

CHROMA_PATH = "./chroma_db"

ROLE_FILTER_KEY = {
    "employee": "can_read_employee",
    "hr": "can_read_hr",
    "finance": "can_read_finance",
    "admin": "can_read_admin",
}

SYSTEM_PROMPT = """You are a secure Enterprise AI Assistant.
Answer the user's question using ONLY the provided context.
If the context does not contain the answer, say: "I do not have access to information that answers this question, or it is not in your permitted documents."
Do not speculate or extrapolate outside the context. Always cite the source filename when providing facts.

Context:
{context}
"""

def get_active_groq_model(api_key: str) -> str:
    client = Groq(api_key=api_key)
    available = [m.id for m in client.models.list().data]
    for preferred in ["llama-3.1-8b-instant", "llama3-8b-8192", "llama3-70b-8192", "gemma2-9b-it"]:
        if preferred in available:
            return preferred
    return available[0]

def get_vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)

def ask_rag(query: str, user_role: str):
    if user_role not in ROLE_FILTER_KEY:
        raise ValueError(f"Invalid role: {user_role}")

    filter_key = ROLE_FILTER_KEY[user_role]
    vectorstore = get_vectorstore()

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 5,
            "filter": {filter_key: True}
        }
    )

    docs = retriever.invoke(query)

    if not docs:
        return "I could not find any relevant information in the documents your role is authorized to access.", []

    context = "\n\n---\n\n".join(
        [f"[Source: {d.metadata.get('source', 'Unknown')} | Dept: {d.metadata.get('department', 'N/A')}]\n{d.page_content}" for d in docs]
    )

    api_key = os.getenv("GROQ_API_KEY")
    model_name = get_active_groq_model(api_key)

    llm = ChatGroq(
        model=model_name,
        temperature=0,
        groq_api_key=api_key
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}")
    ])

    chain = prompt | llm
    response = chain.invoke({"context": context, "question": query})

    sources = list({d.metadata.get("source", "Unknown") for d in docs})
    return response.content, sources