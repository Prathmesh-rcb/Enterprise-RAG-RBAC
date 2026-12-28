# 🔐 Enterprise RAG Chatbot with Role-Based Access Control (RBAC)

An internal AI assistant that answers questions from PDFs, CSVs, and Excel spreadsheets while restricting sensitive data based on user roles. Access control is enforced directly at the retrieval layer using metadata pre-filtering in ChromaDB so unauthorized documents never reach the LLM.

---

## Author
- **Prathmesh Mante** — [LinkedIn](https://www.linkedin.com/in/prathmesh-mante-4b214b335)

---

## Screenshots

### Access Control / Login Interface
![Login Interface](Screenshot%202026-12-28%20103722.png)

### HR Role Access (Allowed HR & Public Docs with Citations)
![HR Role Access](Screenshot%202026-12-28%20103627.png)

---

## Tech Stack
- **Language:** Python
- **Framework:** LangChain
- **Vector Database:** ChromaDB
- **Embeddings:** HuggingFace (`all-MiniLM-L6-v2`)
- **LLM API:** Groq (Llama)
- **UI:** Streamlit

---

## How It Works
1. **Document Ingestion (`ingest.py`):** Loads PDFs, CSVs, and Excel spreadsheets from `data/public/`, `data/hr/`, and `data/finance/`, splits them into chunks, and tags each chunk with boolean role metadata (`can_read_employee`, `can_read_hr`, `can_read_finance`, `can_read_admin`).
2. **Pre-Filtered Retrieval (`rag_engine.py`):** Before sending any context to the LLM, ChromaDB strictly filters vector search results to match the logged-in user's role.
3. **Interactive UI (`app.py`):** Provides role-based login, source citations, and an Admin re-indexing button.

---

## How to Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
