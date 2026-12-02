
import json
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "extracted" / "documents.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "extracted" / "recursive_chunks.jsonl"


def load_documents():
    documents = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            documents.append(json.loads(line))

    return documents


def create_recursive_chunks(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    all_chunks = []

    for document in documents:
        text_chunks = splitter.split_text(document["text"])

        for index, chunk_text in enumerate(text_chunks):
            all_chunks.append({
                "source": document["source"],
                "page": document["page"],
                "doc_type": document["doc_type"],
                "chunk_index": index,
                "text": chunk_text,
                "character_count": len(chunk_text)
            })

    return all_chunks


def save_chunks(chunks):
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("Saved recursive chunks to:", OUTPUT_FILE)


if __name__ == "__main__":
    documents = load_documents()
    chunks = create_recursive_chunks(documents)

    save_chunks(chunks)

    print("\n========== RECURSIVE CHARACTER CHUNKING ==========")
    print("Documents:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:5]:
        print("\nSource:", chunk["source"])
        print("Chunk index:", chunk["chunk_index"])
        print("Character count:", chunk["character_count"])
        print("Text:", chunk["text"][:180])

    print("\nRecursive chunking completed!")
