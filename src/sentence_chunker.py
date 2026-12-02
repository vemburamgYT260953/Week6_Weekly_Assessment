
import json
import re
from pathlib import Path
import tiktoken

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "extracted" / "documents.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "extracted" / "sentence_chunks.jsonl"

encoding = tiktoken.get_encoding("cl100k_base")


def load_documents():
    documents = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            documents.append(json.loads(line))

    return documents


def sentence_chunk(text, max_tokens=128):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    chunks = []
    current_sentences = []
    current_tokens = 0

    for sentence in sentences:
        sentence_tokens = len(encoding.encode(sentence))

        if current_sentences and current_tokens + sentence_tokens > max_tokens:
            chunk_text = " ".join(current_sentences)

            chunks.append({
                "text": chunk_text,
                "token_count": current_tokens
            })

            current_sentences = []
            current_tokens = 0

        current_sentences.append(sentence)
        current_tokens += sentence_tokens

    if current_sentences:
        chunk_text = " ".join(current_sentences)

        chunks.append({
            "text": chunk_text,
            "token_count": current_tokens
        })

    return chunks


def create_sentence_chunks(documents):
    all_chunks = []

    for document in documents:
        chunks = sentence_chunk(
            document["text"],
            max_tokens=128
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "source": document["source"],
                "page": document["page"],
                "doc_type": document["doc_type"],
                "chunk_index": index,
                "text": chunk["text"],
                "token_count": chunk["token_count"]
            })

    return all_chunks


def save_chunks(chunks):
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("Saved sentence chunks to:", OUTPUT_FILE)


if __name__ == "__main__":
    documents = load_documents()
    chunks = create_sentence_chunks(documents)

    save_chunks(chunks)

    print("\n========== SENTENCE-BASED CHUNKING ==========")
    print("Documents:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:5]:
        print("\nSource:", chunk["source"])
        print("Chunk index:", chunk["chunk_index"])
        print("Token count:", chunk["token_count"])
        print("Text:", chunk["text"][:180])

    print("\nSentence-based chunking completed!")
