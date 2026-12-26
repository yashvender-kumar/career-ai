from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DB_DIR = Path(__file__).resolve().parents[2] / "faiss_db"


# Embedding model
def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


# Text ko chunks mein todkar user ke vector DB mein save karo
def add_document(text: str, user_id: int) -> int:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=250)
    chunks = splitter.split_text(text)

    path = DB_DIR / str(user_id)
    embeddings = get_embeddings()

    if path.exists():
        db = FAISS.load_local(str(path), embeddings,
                              allow_dangerous_deserialization=True)
        db.add_texts(chunks)
    else:
        db = FAISS.from_texts(chunks, embeddings)

    db.save_local(str(path))
    return len(chunks)


# Sawaal se milte-julte chunks nikalo
def search_documents(question: str, user_id: int) -> str:
    path = DB_DIR / str(user_id)

    if not path.exists():
        return ""

    db = FAISS.load_local(str(path), get_embeddings(),
                          allow_dangerous_deserialization=True)

    return "\n\n".join(d.page_content for d in db.similarity_search(question, k=4))