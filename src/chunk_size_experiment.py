
import json
import numpy as np
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path


DATA_PATH = Path("data/extracted/documents.jsonl")
MODEL_NAME = "all-MiniLM-L6-v2"

CHUNK_SIZES = [128, 256, 512, 1024]

CHUNK_OVERLAP = 20

QUESTIONS = [
    {
        "query": "What resources can organizations rent through cloud computing?",
        "expected_source": "cloud_computing.pdf",
    },
    {
        "query": "How does cloud computing reduce infrastructure maintenance?",
        "expected_source": "cloud_computing.pdf",
    },
    {
        "query": "What does Infrastructure as a Service provide?",
        "expected_source": "cloud_computing.pdf",
    },
    {
        "query": "What is the purpose of Platform as a Service?",
        "expected_source": "cloud_computing.pdf",
    },
    {
        "query": "How does encryption protect cloud information?",
        "expected_source": "cloud_computing.pdf",
    },
    {
        "query": "How do computers learn patterns from data?",
        "expected_source": "machine_learning.pdf",
    },
    {
        "query": "What is the difference between classification and regression?",
        "expected_source": "machine_learning.pdf",
    },
    {
        "query": "What type of examples does supervised learning use?",
        "expected_source": "machine_learning.pdf",
    },
    {
        "query": "How does clustering help with unlabeled data?",
        "expected_source": "machine_learning.pdf",
    },
    {
        "query": "What is the purpose of dimensionality reduction?",
        "expected_source": "machine_learning.pdf",
    },
]


def load_documents():
    documents = []

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            if record.get("page") is not None:
                documents.append(record)

    return documents

def create_chunks(documents, chunk_size):
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=chunk_size,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = []

    for document in documents:
        text = document["text"]

        document_chunks = splitter.split_text(text)

        for chunk_index, chunk_text in enumerate(document_chunks):
            chunks.append({
                "source": document["source"],
                "page": document["page"],
                "chunk_index": chunk_index,
                "text": chunk_text,
            })

    return chunks

def generate_embeddings(chunks, model):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    return embeddings

def retrieve_answer(query, chunks, embeddings, model):
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    similarities = cosine_similarity(
        query_embedding,
        embeddings
    )[0]

    best_index = int(np.argmax(similarities))

    best_chunk = chunks[best_index]
    best_score = float(similarities[best_index])

    return {
        "source": best_chunk["source"],
        "page": best_chunk["page"],
        "text": best_chunk["text"],
        "score": best_score,
    }


if __name__ == "__main__":
     documents = load_documents()

     print("========== RETRIEVAL EVALUATION DATASET ==========")
     print("Documents loaded:", len(documents))
     print("Evaluation questions:", len(QUESTIONS))

     for index, question in enumerate(QUESTIONS, start=1):
         print(f"{index}. {question['query']}")
         print("   Expected:", question["expected_source"])

if __name__ == "__main__":
    documents = load_documents()

    print("========== CHUNK SIZE COMPARISON ==========")

    for size in CHUNK_SIZES:
        chunks = create_chunks(documents, size)

        print(
            f"Chunk size: {size:4} tokens | "
            f"Total chunks: {len(chunks)}"
        )


if __name__ == "__main__":
    documents = load_documents()

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("\n========== EMBEDDING GENERATION ==========")

    for size in CHUNK_SIZES:
        chunks = create_chunks(documents, size)
        embeddings = generate_embeddings(chunks, model)

        print(f"\nChunk size: {size}")
        print("Total chunks:", len(chunks))
        print("Embedding shape:", embeddings.shape)
        print("Vector dimensions:", embeddings.shape[1])


if __name__ == "__main__":
    documents = load_documents()

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    results = []

    for size in CHUNK_SIZES:
        print(f"\n{'='*55}")
        print(f"EVALUATING CHUNK SIZE: {size}")
        print(f"{'='*55}")

        chunks = create_chunks(documents, size)
        embeddings = generate_embeddings(chunks, model)

        correct = 0

        for index, question in enumerate(QUESTIONS, start=1):
            result = retrieve_answer(
                question["query"],
                chunks,
                embeddings,
                model,
            )

            is_correct = (
                result["source"] == question["expected_source"]
            )

            if is_correct:
                correct += 1

            print(
                f"Q{index}: {'PASS' if is_correct else 'FAIL'} | "
                f"Expected: {question['expected_source']} | "
                f"Retrieved: {result['source']} | "
                f"Score: {result['score']:.4f}"
            )

        hit_rate = (correct / len(QUESTIONS)) * 100

        results.append({
            "chunk_size": size,
            "total_chunks": len(chunks),
            "correct": correct,
            "hit_rate": hit_rate,
        })

    print("\n========== FINAL COMPARISON ==========")

    print(
        f"{'Chunk Size':<15}"
        f"{'Chunks':<12}"
        f"{'Correct':<12}"
        f"{'Hit Rate':<12}"
    )

    for result in results:
        print(
            f"{result['chunk_size']:<15}"
            f"{result['total_chunks']:<12}"
            f"{result['correct']:<12}"
            f"{result['hit_rate']:.2f}%"
        )
