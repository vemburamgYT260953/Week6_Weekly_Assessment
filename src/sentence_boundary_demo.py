
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "extracted"


def load_chunks(filename):
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def main():
    fixed_chunks = load_chunks("fixed_chunks.jsonl")
    sentence_chunks = load_chunks("sentence_chunks.jsonl")

    source = "artificial_intelligence.docx"

    fixed = [
        chunk for chunk in fixed_chunks
        if chunk["source"] == source
    ]

    sentence = [
        chunk for chunk in sentence_chunks
        if chunk["source"] == source
    ]

    print("\n========== FIXED-SIZE CHUNKING ==========")

    for chunk in fixed[:2]:
        print(f"\nChunk {chunk['chunk_index']}")
        print(chunk["text"][-250:])

    print("\n========== SENTENCE-BASED CHUNKING ==========")

    for chunk in sentence[:2]:
        print(f"\nChunk {chunk['chunk_index']}")
        print(chunk["text"][-250:])

    print("\nSentence boundary demonstration completed!")


if __name__ == "__main__":
    main()
