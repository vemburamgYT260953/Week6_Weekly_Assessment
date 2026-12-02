
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "extracted" / "chunks_with_ids.jsonl"


def load_chunks():
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            chunks.append(json.loads(line))

    return chunks


def upsert_chunks(store, chunks):
    for chunk in chunks:
        chunk_id = chunk["chunk_id"]

        # Existing IDs are updated instead of duplicated.
        store[chunk_id] = chunk

    return store


def main():
    chunks = load_chunks()

    vector_store = {}

    print("Initial vector count:", len(vector_store))

    upsert_chunks(vector_store, chunks)

    first_count = len(vector_store)
    print("After first indexing:", first_count)

    upsert_chunks(vector_store, chunks)

    second_count = len(vector_store)
    print("After second indexing:", second_count)

    print("\n========== UPSERT VERIFICATION ==========")
    print("First indexing count:", first_count)
    print("Second indexing count:", second_count)
    print("Duplicate records created:", second_count - first_count)
    print("Stable upsert successful:", first_count == second_count)


if __name__ == "__main__":
    main()
