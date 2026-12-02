
import json
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "extracted" / "chunks_with_metadata.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "extracted" / "chunks_with_ids.jsonl"

NAMESPACE = uuid.NAMESPACE_URL


def generate_chunk_id(chunk):
    unique_value = (
        f"{chunk['source']}|"
        f"{chunk['page']}|"
        f"{chunk['chunk_index']}"
    )

    return str(uuid.uuid5(NAMESPACE, unique_value))


def main():
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            chunk = json.loads(line)

            chunk["chunk_id"] = generate_chunk_id(chunk)

            chunks.append(chunk)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("Saved stable IDs to:", OUTPUT_FILE)
    print("Total chunks:", len(chunks))

    print("\n========== STABLE ID EXAMPLES ==========")

    for chunk in chunks[:5]:
        print("\nSource:", chunk["source"])
        print("Chunk index:", chunk["chunk_index"])
        print("Stable ID:", chunk["chunk_id"])

    print("\nStable ID generation completed!")


if __name__ == "__main__":
    main()
