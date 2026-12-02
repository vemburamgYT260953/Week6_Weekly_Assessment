
import time
import numpy as np
import faiss

NUM_VECTORS = 50_000
DIMENSIONS = 128
NUM_QUERIES = 100
TOP_K = 10

np.random.seed(42)

print("Generating random vectors...")

database = np.random.random(
    (NUM_VECTORS, DIMENSIONS)
).astype("float32")

queries = np.random.random(
    (NUM_QUERIES, DIMENSIONS)
).astype("float32")

print("Database shape:", database.shape)
print("Query shape:", queries.shape)

# Exact search
print("\nBuilding exact index...")

exact_index = faiss.IndexFlatL2(DIMENSIONS)
exact_index.add(database)

start = time.perf_counter()
exact_distances, exact_indices = exact_index.search(
    queries, TOP_K
)
exact_time = time.perf_counter() - start

print("Exact search completed.")

# Build HNSW index
print("\nBuilding HNSW index...")

hnsw_index = faiss.IndexHNSWFlat(DIMENSIONS, 32)
hnsw_index.hnsw.efConstruction = 100

# IMPORTANT: Add vectors BEFORE searching
hnsw_index.add(database)

print("HNSW index contains:", hnsw_index.ntotal)

# Tune efSearch
print("\n========== HNSW PARAMETER TUNING ==========")

for ef in [32, 64, 128, 256]:
    hnsw_index.hnsw.efSearch = ef

    start = time.perf_counter()

    distances, indices = hnsw_index.search(
        queries, TOP_K
    )

    elapsed = time.perf_counter() - start

    recalls = []

    for exact, approximate in zip(
        exact_indices, indices
    ):
        overlap = len(set(exact) & set(approximate))
        recalls.append(overlap / TOP_K)

    recall = np.mean(recalls)

    print(
        f"efSearch={ef:3d} | "
        f"Time={elapsed:.4f}s | "
        f"Recall@10={recall:.4f}"
    )

print("\nExact search time: {:.4f}s".format(exact_time))

print("\n========== EXPERIMENT COMPLETED ==========")
