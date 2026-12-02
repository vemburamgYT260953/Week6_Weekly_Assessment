
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

STORAGE_PATH = "data/qdrant_storage"
COLLECTION_NAME = "weekly_documents"
MODEL_NAME = "all-MiniLM-L6-v2"

def main():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    client = QdrantClient(path=STORAGE_PATH)

    try:
        query = "How does machine learning learn patterns from data?"

        print("\nSearch query:", query)

        query_vector = model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=5,
            with_payload=True
        ).points

        print("\n========== QDRANT SEARCH RESULTS ==========")

        for rank, result in enumerate(results, start=1):
            payload = result.payload

            print(f"\nRank: {rank}")
            print(f"Score: {result.score:.4f}")
            print(f"Source: {payload['source']}")
            print(f"Page: {payload['page']}")
            print(f"Category: {payload['category']}")
            print(f"Chunk index: {payload['chunk_index']}")
            print(f"Text: {payload['text'][:300]}")

    finally:
        client.close()


if __name__ == "__main__":
    main()
