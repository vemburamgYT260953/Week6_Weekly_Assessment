from pathlib import Path

from fastapi import FastAPI, Depends, File, HTTPException, UploadFile, status
from qdrant_client import QdrantClient

from api.auth import verify_api_key
from api.schemas import (
    SearchRequest,
    SearchResponse,
    DocumentUploadResponse,
    HealthResponse,
)
from src.search import search_documents
from src.vector_store import index_document


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "documents" / "uploads"
STORAGE_PATH = BASE_DIR / "data" / "qdrant_storage"
COLLECTION_NAME = "weekly_documents"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Week 6 Semantic Document Search API",
    description="Search and upload documents using embeddings and Qdrant.",
    version="1.0.0",
)


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Check API and Qdrant collection status."""

    client = QdrantClient(path=str(STORAGE_PATH))

    try:
        collection = client.get_collection(COLLECTION_NAME)

        return {
            "status": "healthy",
            "collection": COLLECTION_NAME,
            "total_points": collection.points_count,
        }
    finally:
        client.close()


@app.post(
    "/search",
    response_model=SearchResponse,
    dependencies=[Depends(verify_api_key)],
)
def search(request: SearchRequest):
    """Search documents using semantic similarity."""

    results = search_documents(
        query=request.query,
        top_k=request.top_k,
        doc_type=request.doc_type,
        min_score=request.min_score,
    )

    return {
        "query": request.query,
        "total_results": len(results),
        "results": results,
    }


@app.post(
    "/documents",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def upload_document(file: UploadFile = File(...)):
    """Upload and index a PDF, DOCX, or TXT document."""

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required.",
        )

    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()

    if extension not in {".pdf", ".docx", ".txt"}:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, and TXT files are supported.",
        )

    file_path = UPLOAD_DIR / filename

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        file_path.write_bytes(content)

        result = index_document(file_path)

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document indexing failed: {str(error)}",
        )

    finally:
        await file.close()