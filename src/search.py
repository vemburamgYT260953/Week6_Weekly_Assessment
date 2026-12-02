
from pathlib import Path

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "weekly_documents"
STORAGE_PATH = Path("data/qdrant_storage")


# Load model once when this module is initialized
print("Loading embedding model...")
model = SentenceTransformer(MODEL_NAME)
print("Embedding model loaded successfully.")


def search_documents(
    query: str,
    top_k: int = 5,
    doc_type: str | None = None,
    min_score: float | None = None
):
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    query_filter = None

    if doc_type:
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="doc_type",
                    match=models.MatchValue(value=doc_type)
                )
            ]
        )

    client = QdrantClient(path=str(STORAGE_PATH))

    try:
        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            query_filter=query_filter,
            limit=top_k,
            with_payload=True
        ).points

        response = []

        for result in results:
            payload = result.payload or {}

            if min_score is not None and result.score < min_score:
                continue

            response.append({
                "source": payload.get("source"),
                "page": payload.get("page"),
                "section": payload.get("section"),
                "score": round(float(result.score), 4),
                "text": payload.get("text")
            })

        return response

    finally:
        client.close()
