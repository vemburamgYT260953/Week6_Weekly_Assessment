
from pathlib import Path
from qdrant_client import QdrantClient, models

# Persistent Qdrant storage
STORAGE_PATH = Path("data/qdrant_storage")
STORAGE_PATH.mkdir(parents=True, exist_ok=True)

client = QdrantClient(path=str(STORAGE_PATH))

COLLECTION_NAME = "weekly_documents"

# Create collection if it does not exist
if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )
    print("Collection created successfully!")
else:
    print("Collection already exists.")

# Verify collection
info = client.get_collection(COLLECTION_NAME)

print("\n========== QDRANT COLLECTION ==========")
print("Collection:", COLLECTION_NAME)
print("Vector size:", info.config.params.vectors.size)
print("Distance:", info.config.params.vectors.distance)
print("Points count:", info.points_count)
print("Storage:", STORAGE_PATH.resolve())

client.close()
print("\nQdrant client closed successfully.")