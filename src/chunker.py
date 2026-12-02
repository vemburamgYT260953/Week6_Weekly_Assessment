
import json
from pathlib import Path
import tiktoken


BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "extracted" / "documents.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "extracted" / "fixed_chunks.jsonl"

encoding = tiktoken.get_encoding("cl100k_base")


def load_documents():
    documents = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            documents.append(json.loads(line))

    return documents


def fixed_size_chunk(text, chunk_size=128, overlap=20):
    tokens = encoding.encode(text)
    chunks = []
    start = 0

    while start < len(tokens):
        end = start + chunk_size

        chunk_tokens = tokens[start:end]

        chunks.append({
            "text": encoding.decode(chunk_tokens),
            "token_start": start,
            "token_end": min(end, len(tokens)),
            "token_count": len(chunk_tokens)
        })

        if end >= len(tokens):
            break

        start = end - overlap

    return chunks

def create_fixed_chunks(documents):
    all_chunks = []

    for document in documents:
        text_chunks = fixed_size_chunk(
            document["text"],
            chunk_size=128,
            overlap=20
        )

        for index, chunk in enumerate(text_chunks):
            all_chunks.append({
                "source": document["source"],
                "page": document["page"],
                "doc_type": document["doc_type"],
                "chunk_index": index,
                "text": chunk["text"],
                "token_start": chunk["token_start"],
                "token_end": chunk["token_end"],
                "token_count": chunk["token_count"]
            })

    return all_chunks


def save_chunks(chunks):
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("\nSaved chunks to:", OUTPUT_FILE)


if __name__ == "__main__":
    documents = load_documents()

    chunks = create_fixed_chunks(documents)

    save_chunks(chunks)

    print("\n========== FIXED-SIZE CHUNKING ==========")
    print("Documents:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:5]:
        print("\nSource:", chunk["source"])
        print("Chunk index:", chunk["chunk_index"])
        print("Token count:", chunk["token_count"])
        print("Text:", chunk["text"][:150])

    print("\nFixed-size chunking completed!")
