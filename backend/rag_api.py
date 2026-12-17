
import os
import sys
from fastapi import APIRouter
from pydantic import BaseModel, Field

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAG_DIR = os.path.join(BASE_DIR, "rag")

sys.path.insert(0, RAG_DIR)

from retriever import retrieve_documents

router = APIRouter()

class RAGSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    top_k: int = Field(default=3, ge=1, le=6)

@router.post("/search-venues")
def search_venues(request: RAGSearchRequest):
    results = retrieve_documents(
        request.query,
        top_k=request.top_k
    )

    return {
        "status": "success",
        "query": request.query,
        "sources": results
    }
