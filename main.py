from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import models, rag_engine
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Financial Doc Management")

#AUTH ENDPOINTS
@app.post("/auth/register")
async def register(username: str, password: str, db: Session = Depends(SessionLocal)):
    # Simple registration logic
    user = models.User(username=username, hashed_password=password)
    db.add(user)
    db.commit()
    return {"message": "User registered"}

#DOCUMENT ENDPOINTS
@app.post("/documents/upload")
async def upload_document(
    title: str, 
    company: str, 
    doc_type: str, 
    file: UploadFile = File(...), 
    db: Session = Depends(SessionLocal)
):
    # Save File Metadata
    db_doc = models.Document(title=title, company_name=company, document_type=doc_type)
    db.add(db_doc)
    db.commit()
    
    # Extract Text & Index in Vector DB
    content = await file.read()
    text_content = content.decode('utf-8') # Simplification for text files
    rag_engine.index_document_content(text_content, str(db_doc.id))
    
    return {"document_id": db_doc.id, "status": "Indexed"}

#RAG ENDPOINTS
@app.post("/rag/search")
async def perform_search(query: str):
    # Semantic search implementation
    results = rag_engine.semantic_search(query)
    return {"results": results}