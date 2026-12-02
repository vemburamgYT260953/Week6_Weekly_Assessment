
import hashlib
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

from src.search import model
from src.extractor import extract_document
from src.chunker import fixed_size_chunk
from src.metadata import detect_section_heading


BASE_DIR = Path(__file__).resolve().parent.parent

STORAGE_PATH = BASE_DIR / "data" / "qdrant_storage"
COLLECTION_NAME = "weekly_documents"

BATCH_SIZE = 16
NAMESPACE = uuid.NAMESPACE_URL

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def create_chunk_id(source, chunk_index, text):
    """Generate a deterministic ID for each document chunk."""

    content_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    unique_value = f"{source}|{chunk_index}|{content_hash}"

    return str(uuid.uuid5(NAMESPACE, unique_value))


def index_document(file_path):
    """Extract, chunk, embed and index one uploaded document."""

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF, DOCX and TXT files are supported.")

    print("Extracting document:", file_path.name)

    extracted_documents = extract_document(file_path)

    if not extracted_documents:
        raise ValueError("No readable text found in the document.")

    chunks = []

    for document in extracted_documents:

        text_chunks = fixed_size_chunk(
            document["text"],
            chunk_size=128,
            overlap=20
        )

        for index, item in enumerate(text_chunks):

            source = f"uploads/{file_path.name}"

            chunk_id = create_chunk_id(
                source,
                index,
                item["text"]
            )

            chunks.append({
                "chunk_id": chunk_id,
                "source": source,
                "page": document.get("page"),
                "doc_type": document["doc_type"],
                "section": detect_section_heading(item["text"]),
                "chunk_index": index,
                "text": item["text"]
            })

    if not chunks:
        raise ValueError("Document produced no text chunks.")

    print("Total chunks:", len(chunks))

    client = QdrantClient(path=str(STORAGE_PATH))

    try:
        # Remove previous chunks for this uploaded filename.
        # This prevents stale chunks after a document is replaced.
        client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source",
                            match=models.MatchValue(
                                value=f"uploads/{file_path.name}"
                            )
                        )
                    ]
                )
            ),
            wait=True
        )

        # Embed and insert in batches.
        for start in range(0, len(chunks), BATCH_SIZE):

            batch = chunks[start:start + BATCH_SIZE]

            texts = [chunk["text"] for chunk in batch]

            vectors = model.encode(
                texts,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False
            )

            points = []

            for chunk, vector in zip(batch, vectors):

                points.append(
                    models.PointStruct(
                        id=chunk["chunk_id"],
                        vector=vector.tolist(),
                        payload={
                            "source": chunk["source"],
                            "page": chunk["page"],
                            "doc_type": chunk["doc_type"],
                            "category": chunk["doc_type"],
                            "section": chunk["section"],
                            "chunk_index": chunk["chunk_index"],
                            "text": chunk["text"]
                        }
                    )
                )

            client.upsert(
                collection_name=COLLECTION_NAME,
                points=points,
                wait=True
            )

        info = client.get_collection(COLLECTION_NAME)

        return {
            "filename": file_path.name,
            "chunks_indexed": len(chunks),
            "collection": COLLECTION_NAME,
            "total_points": info.points_count
        }

    finally:
        client.close()
