
import json
from pathlib import Path

from qdrant_client import QdrantClient

DATA_PATH = Path("data/extracted/chunks_with_ids.jsonl")
STORAGE_PATH = "data/qdrant_storage"
COLLECTION_NAME = "weekly_documents"


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        chunks = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    client = QdrantClient(path=STORAGE_PATH)

    try:
        updated = 0

        for chunk in chunks:
            payload = {
                "doc_type": chunk.get("doc_type"),
                "section": chunk.get("section_heading")
            }

            client.set_payload(
                collection_name=COLLECTION_NAME,
                payload=payload,
                points=[str(chunk["chunk_id"])]
            )

            updated += 1

        info = client.get_collection(COLLECTION_NAME)

        print("========== TASK 4 METADATA UPDATE ==========")
        print("Records processed:", updated)
        print("Qdrant points:", info.points_count)
        print("Vectors re-created: No")

        records, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=2,
            with_payload=True,
            with_vectors=False
        )

        print("\nUpdated payload samples:")
        for record in records:
            print(record.payload)

    finally:
        client.close()


if __name__ == "__main__":
    main()
