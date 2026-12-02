
import json
from pathlib import Path

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

DATA_PATH = Path("data/extracted/chunks_with_ids.jsonl")
STORAGE_PATH = "data/qdrant_storage"
COLLECTION_NAME = "weekly_documents"

MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 16


def load_chunks():
    chunks = []

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def restore_all_points(client, model, chunks):
    """Restore all original document chunks."""

    print("\nRestoring all document chunks...")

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
            payload = {
                "source": chunk["source"],
                "page": chunk.get("page"),
                "category": chunk.get("doc_type", "General"),
                "chunk_index": chunk["chunk_index"],
                "text": chunk["text"]
            }

            points.append(
                models.PointStruct(
                    id=str(chunk["chunk_id"]),
                    vector=vector.tolist(),
                    payload=payload
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

    print("All original points restored.")


def main():
    print("Loading document chunks...")
    chunks = load_chunks()

    model = SentenceTransformer(MODEL_NAME)
    client = QdrantClient(path=STORAGE_PATH)

    try:
        # Step 1: Check collection before deletion
        before_count = client.get_collection(
            COLLECTION_NAME
        ).points_count

        print("\n========== BEFORE DELETION ==========")
        print("Total points:", before_count)

        # Step 2: Count matching records
        matching_points, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="source",
                        match=models.MatchValue(
                            value="cloud_computing.pdf"
                        )
                    )
                ]
            ),
            limit=100,
            with_payload=True,
            with_vectors=False
        )

        delete_count = len(matching_points)

        print(
            "Cloud computing records to delete:",
            delete_count
        )

        # Step 3: Delete matching records
        client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source",
                            match=models.MatchValue(
                                value="cloud_computing.pdf"
                            )
                        )
                    ]
                )
            ),
            wait=True
        )

        after_delete = client.get_collection(
            COLLECTION_NAME
        ).points_count

        print("\n========== AFTER DELETION ==========")
        print("Points before deletion:", before_count)
        print("Points after deletion:", after_delete)
        print("Points deleted:", before_count - after_delete)

        # Step 4: Restore all original points
        restore_all_points(client, model, chunks)

        final_count = client.get_collection(
            COLLECTION_NAME
        ).points_count

        print("\n========== RESTORATION VERIFICATION ==========")
        print("Original points:", len(chunks))
        print("Final points:", final_count)

        if final_count == len(chunks):
            print("SUCCESS: All original points restored.")
        else:
            print("WARNING: Point count does not match.")

    finally:
        client.close()
        print("\nQdrant client closed successfully.")


if __name__ == "__main__":
    main()
