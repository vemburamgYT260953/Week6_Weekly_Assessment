
from sentence_transformers import SentenceTransformer
import numpy as np
import time


# 10 sample sentences
sentences = [
    "Machine learning helps computers learn from data.",
    "Deep learning uses neural networks.",
    "Artificial intelligence makes machines intelligent.",
    "Python is a popular programming language.",
    "Cloud computing provides servers over the internet.",
    "Amazon Web Services offers cloud services.",
    "A database stores and manages information.",
    "Vector databases store numerical embeddings.",
    "Semantic search finds information based on meaning.",
    "Natural language processing helps computers understand text."
]


def generate_local_embeddings(texts):
    print("Loading local embedding model...")

    start_time = time.time()

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    embeddings = model.encode(texts)

    elapsed_time = time.time() - start_time

    return model, np.array(embeddings), elapsed_time

def generate_sample_api_embeddings(texts):
    """
    Sample API simulation.
    This does NOT call OpenAI.
    """

    print("\nUsing SAMPLE API mode (simulation)...")

    start_time = time.time()

    # Simulated API response with 1536 dimensions
    rng = np.random.default_rng(42)
    embeddings = rng.normal(size=(len(texts), 1536))

    elapsed_time = time.time() - start_time

    return embeddings, elapsed_time


if __name__ == "__main__":
    model, embeddings, elapsed = generate_local_embeddings(sentences)

    
    api_embeddings, api_elapsed = generate_sample_api_embeddings(sentences)

    print("\n========== SAMPLE API RESULTS ==========")
    print("Number of sentences:", len(sentences))
    print("Embedding shape:", api_embeddings.shape)
    print("Embedding dimensions:", api_embeddings.shape[1])
    print(f"Elapsed time: {api_elapsed:.6f} seconds")

    print("\n========== MODEL COMPARISON ==========")
    print("Local model dimensions:", embeddings.shape[1])
    print("Sample API dimensions:", api_embeddings.shape[1])
    print("Note: Sample API values are simulated, not real OpenAI embeddings.")


    print("\n========== LOCAL EMBEDDING RESULTS ==========")
    print("Number of sentences:", len(sentences))
    print("Embedding shape:", embeddings.shape)
    print("Embedding dimensions:", embeddings.shape[1])
    print(f"Elapsed time: {elapsed:.4f} seconds")

    print("\nFirst sentence:")
    print(sentences[0])

    print("\nFirst sentence embedding (first 10 values):")
    print(embeddings[0][:10])

    print("\nTask 1 - Step 1 completed!")



