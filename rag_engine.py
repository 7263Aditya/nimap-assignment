from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os

# Set your API Key
os.environ["OPENAI_API_KEY"] = "your_openai_api_key_here"

embeddings = OpenAIEmbeddings()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# Local storage for the vector index
DB_FAISS_PATH = 'vectorstore/db_faiss'

def index_document_content(text: str, doc_id: str):
    chunks = text_splitter.split_text(text)
    # Add metadata to each chunk to link back to the SQL ID
    metadatas = [{"document_id": doc_id} for _ in chunks]
    vector_db = FAISS.from_texts(chunks, embeddings, metadatas=metadatas)
    
    if os.path.exists(DB_FAISS_PATH):
        existing_db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
        existing_db.merge_from(vector_db)
        existing_db.save_local(DB_FAISS_PATH)
    else:
        vector_db.save_local(DB_FAISS_PATH)

def semantic_search(query: str, top_k: int = 5):
    if not os.path.exists(DB_FAISS_PATH):
        return []
    db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    # Perform search
    docs = db.similarity_search(query, k=top_k)
    return [{"content": d.page_content, "metadata": d.metadata} for d in docs]