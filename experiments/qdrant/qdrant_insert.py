
import json
from pathlib import Path

from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

# Configuration
DATA_PATH = Path("data/extracted/chunks_with_ids.jsonl")
STORAGE_PATH = "data/qdrant_storage"
COLLECTION_NAME = "weekly_documents"

BATCH_SIZE = 16
MODEL_NAME = "all-MiniLM-L6-v2"


def load_chunks():
    chunks = []

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():
    print("Loading document chunks...")

    chunks = load_chunks()
    print("Total chunks:", len(chunks))

    print("\nLoading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    client = QdrantClient(path=STORAGE_PATH)

    try:
        for start in tqdm(range(0, len(chunks), BATCH_SIZE)):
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
                point_id = str(chunk["chunk_id"])

                payload = {
                    "source": chunk["source"],
                    "page": chunk.get("page"),
                    "category": chunk.get("doc_type", "General"),
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"]
                }

                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=vector.tolist(),
                        payload=payload
                    )
                )

            client.upsert(
                collection_name=COLLECTION_NAME,
                points=points,
                wait=True
            )

        info = client.get_collection(COLLECTION_NAME)

        print("\n========== QDRANT INSERTION ==========")
        print("Input chunks:", len(chunks))
        print("Points stored:", info.points_count)
        print("Vector dimension:", 384)
        print("Batch size:", BATCH_SIZE)

    finally:
        client.close()


if __name__ == "__main__":
    main()
