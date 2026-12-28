import os
import pandas as pd
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

CHROMA_PATH = "./chroma_db"
DATA_DIR = "./data"

ROLE_MAPPING = {
    "public": {"can_read_employee": True, "can_read_hr": True, "can_read_finance": True, "can_read_admin": True},
    "hr": {"can_read_employee": False, "can_read_hr": True, "can_read_finance": False, "can_read_admin": True},
    "finance": {"can_read_employee": False, "can_read_hr": False, "can_read_finance": True, "can_read_admin": True},
}

def load_spreadsheet(file_path: str) -> list[Document]:
    docs = []
    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
        for idx, row in df.iterrows():
            content = " | ".join([f"{col}: {val}" for col, val in row.items()])
            docs.append(Document(page_content=content, metadata={"source": os.path.basename(file_path), "row": idx + 1}))
    elif file_path.endswith((".xlsx", ".xls")):
        xls = pd.ExcelFile(file_path)
        for sheet_name in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=sheet_name)
            for idx, row in df.iterrows():
                content = f"Sheet: {sheet_name} | " + " | ".join([f"{col}: {val}" for col, val in row.items()])
                docs.append(Document(page_content=content, metadata={"source": os.path.basename(file_path), "sheet": sheet_name, "row": idx + 1}))
    return docs

def ingest_documents():
    all_docs = []

    for folder, permissions in ROLE_MAPPING.items():
        folder_path = os.path.join(DATA_DIR, folder)
        if not os.path.exists(folder_path):
            os.makedirs(folder_path, exist_ok=True)
            continue

        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            docs = []

            if filename.endswith(".pdf"):
                loader = PyPDFLoader(file_path)
                docs = loader.load()
            elif filename.endswith((".csv", ".xlsx", ".xls")):
                docs = load_spreadsheet(file_path)

            for doc in docs:
                doc.metadata.update(permissions)
                doc.metadata["department"] = folder
                doc.metadata["source"] = filename
            all_docs.extend(docs)

    if not all_docs:
        print("No documents found in ./data/. Add PDFs, CSVs, or Excel files to ingest.")
        return

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = text_splitter.split_documents(all_docs)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    print(f"Successfully ingested {len(chunks)} chunks into {CHROMA_PATH}.")

if __name__ == "__main__":
    ingest_documents()