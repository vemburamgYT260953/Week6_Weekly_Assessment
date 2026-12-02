Week 6 – Task 3: Approximate Nearest Neighbors (ANN) and Vector Databases

1. Project Overview

This task explores Approximate Nearest Neighbor (ANN) search, HNSW indexing, FAISS, and Qdrant vector database.

The main objectives are:

- Understand Exact Search vs Approximate Search.
- Implement ANN using FAISS HNSW.
- Measure search performance and Recall@10.
- Experiment with different HNSW "efSearch" values.
- Store document embeddings in Qdrant.
- Perform semantic search using vector similarity.
- Apply metadata filtering.
- Test payload indexing.
- Verify upsert and delete operations.
- Compare pgvector and Qdrant.

2. Technologies Used

Technology| Purpose
Python 3.12| Programming language
FAISS| Vector similarity search
Qdrant| Vector database
Sentence Transformers| Generate embeddings
all-MiniLM-L6-v2| Local embedding model
NumPy| Numerical operations
tqdm| Progress bars

3. Approximate Nearest Neighbor (ANN)

What is Exact Search?

Exact search compares the query vector against every vector in the database and returns the closest matches.

Advantages:

- Accurate nearest-neighbor results.
- Provides a reliable baseline.

Disadvantages:

- Can become slow with large datasets.
- Computational cost increases as the dataset grows.

What is Approximate Search?

Approximate Nearest Neighbor search finds highly similar vectors without necessarily checking every vector.

Advantages:

- Faster search for large datasets.
- Reduces search computation.
- Useful for semantic search applications.

HNSW (Hierarchical Navigable Small World)

HNSW is a graph-based ANN algorithm.

It creates multiple graph layers:

- Upper layers help navigate quickly across the vector space.
- Lower layers provide more detailed nearest-neighbor searching.

Important parameters:

Parameter| Description
M| Maximum graph connections
efConstruction| Controls graph construction quality
efSearch| Controls search accuracy and speed

Increasing "efSearch" generally improves recall but can increase search time.

4. FAISS Exact Search vs HNSW

Experiment Configuration

Parameter| Value
Number of vectors| 50,000
Vector dimensions| 128
Number of queries| 100
Top K| 10
Exact index| IndexFlatL2
ANN index| IndexHNSWFlat
HNSW M| 32
efConstruction| 100

HNSW Tuning Results

efSearch| Search Time| Recall@10
32| 0.0090 sec| 43.50%
64| 0.0180 sec| 61.20%
128| 0.0347 sec| 79.30%
256| 0.0642 sec| 90.70%

Exact search time in the tuning experiment: 0.1826 seconds.

Analysis

- Increasing efSearch improved Recall@10.
- efSearch 32 provided the fastest approximate search.
- efSearch 256 achieved the highest recall among the tested values.
- At efSearch 256, HNSW took 0.0642 seconds compared with 0.1826 seconds for exact search.
- This represents approximately 2.84x faster search in this particular run.

Conclusion: HNSW provides a useful balance between search speed and retrieval accuracy. The best parameter depends on the application's accuracy and latency requirements.

Note: Timings are experimental measurements and may vary between executions and hardware.

5. Qdrant Vector Database Setup

Docker was unavailable in the development environment. Therefore, Qdrant persistent local mode was used instead of Docker-based server deployment.

Collection Configuration

Setting| Value
Collection name| weekly_documents
Vector dimension| 384
Distance metric| Cosine
Embedding model| all-MiniLM-L6-v2
Storage| Local persistent storage
Initial point count| 0

Storage directory:

"data/qdrant_storage/"

Collection Setup

The collection was created using:

client = QdrantClient(path="data/qdrant_storage")

The collection uses 384-dimensional vectors and Cosine distance.

6. Embedding and Inserting Documents

Input file:

"data/extracted/chunks_with_ids.jsonl"

The experiment loaded 67 document chunks and generated embeddings using:

"all-MiniLM-L6-v2"

Insertion Configuration

Parameter| Value
Total chunks| 67
Embedding dimensions| 384
Batch size| 16
Number of batches| 5
Stored points| 67

Each Qdrant point contains:

- Stable UUID point ID
- Document embedding vector
- Source filename
- Page number
- Category
- Chunk index
- Original text

Insertion Result

Input chunks: 67
Points stored: 67
Vector dimension: 384
Batch size: 16

All 67 document chunks were successfully stored.

7. Qdrant Semantic Search

A semantic search experiment was performed using the query:

How does machine learning learn patterns from data?

The query was converted into a 384-dimensional embedding and searched against the Qdrant collection.

Search Results

Rank| Source| Page| Similarity Score
1| machine_learning.pdf| 8| 0.6603
2| machine_learning.pdf| 6| 0.6603
3| machine_learning.pdf| 2| 0.6603
4| machine_learning.pdf| 5| 0.6603
5| machine_learning.pdf| 3| 0.6603

The top results correctly matched the machine learning content.

Note: The repeated scores and content are due to repeated text across PDF pages in the source dataset.

8. Metadata Filtering

Qdrant payload metadata was used to filter document records.

Filter Conditions

category = pdf
AND
page >= 3

Implementation

models.Filter(
    must=[
        models.FieldCondition(
            key="category",
            match=models.MatchValue(value="pdf")
        ),
        models.FieldCondition(
            key="page",
            range=models.Range(gte=3)
        )
    ]
)

Result

Filter: category = pdf AND page >= 3
Matching records returned: 20
Total points in collection: 67

The query returned up to 20 matching records because the scroll limit was set to 20.

9. Payload Indexing

Two payload index creation requests were tested.

Field| Index type
category| KEYWORD
page| INTEGER

Important Environment Limitation

The experiment used Qdrant local persistent mode.

The client displayed this warning:

Payload indexes have no effect in the local Qdrant,
except text indexes with scoring.

Therefore:

- Index creation requests executed successfully.
- Metadata filtering worked correctly.
- Local mode does not use these indexes to accelerate filtering.
- Server-based Qdrant is required to test actual payload index performance.

This limitation is documented rather than claiming an indexing performance improvement.

10. Upsert and Duplicate Prevention

The same 67 document chunks were inserted again using their existing stable UUID IDs.

Results

Test| Count
Before upsert| 67
Input chunks| 67
After upsert| 67
Duplicate records created| 0

Conclusion

Qdrant upsert updates existing points when the same IDs are used.

Stable IDs prevent duplicate point creation during repeated insertion.

This demonstrates idempotent upsert behavior.

11. Delete Using Metadata Filter

The experiment deleted points matching:

source = cloud_computing.pdf

Results

Operation| Points
Before deletion| 67
Matching points deleted| 16
After deletion| 51
Final points after restoration| 67

After verifying deletion, all original document chunks were restored using their stable UUID IDs.

Conclusion

Qdrant supports deletion using metadata filters. Stable IDs allowed the original records to be restored without creating duplicates.

12. pgvector vs Qdrant

Feature| pgvector| Qdrant
Database type| PostgreSQL extension| Dedicated vector database
Storage| PostgreSQL tables| Collections and points
Vector similarity search| Yes| Yes
Cosine distance| Yes| Yes
Metadata filtering| SQL queries| Payload filters
Vector indexing| HNSW, IVFFlat| HNSW
Transactions| PostgreSQL transactions| Qdrant operations
Main advantage| Combines relational and vector data| Dedicated vector search functionality

When to Choose pgvector

- Application already uses PostgreSQL.
- Relational data and embeddings need to be stored together.
- SQL queries and database transactions are important.

When to Choose Qdrant

- Dedicated vector search is required.
- Flexible metadata filtering is important.
- Application focuses heavily on semantic search and retrieval.

Note: This is a conceptual comparison. A separate pgvector benchmark was not performed in this experiment.

13. Project Structure

Week6_Weekly_Assessment/
│
├── data/
│   ├── extracted/
│   │   └── chunks_with_ids.jsonl
│   │
│   └── qdrant_storage/
│
├── experiments/
│   │
│   └── ann/
│       └── ann_experiment.py
│   │
│   └── qdrant/
│       ├── qdrant_setup.py
│       ├── qdrant_insert.py
│       ├── qdrant_search.py
│       ├── qdrant_filter.py
│       └── qdrant_upsert_delete.py
│
├── results/
│   └── task3/
│
└── README_Task3.md

14. How to Run

Activate the virtual environment:

.\venv\Scripts\Activate.ps1

Run the ANN experiment:

python experiments/ann/ann_experiment.py

Create or verify the Qdrant collection:

python experiments/qdrant/qdrant_setup.py

Insert document embeddings:

python experiments/qdrant/qdrant_insert.py

Perform semantic search:

python experiments/qdrant/qdrant_search.py

Test metadata filtering and payload index creation:

python experiments/qdrant/qdrant_filter.py

Test upsert, deletion, and restoration:

python experiments/qdrant/qdrant_upsert_delete.py

Run these scripts sequentially. Close each Qdrant client before starting another script because local storage uses a file lock.

15. Final Conclusion

This task provided practical experience with Approximate Nearest Neighbor search, HNSW indexing, FAISS, and Qdrant.

Key achievements:

1. Implemented exact vector search using FAISS.
2. Implemented HNSW approximate nearest-neighbor search.
3. Compared search speed and Recall@10.
4. Tuned HNSW efSearch parameters.
5. Created a persistent Qdrant collection.
6. Generated and stored 67 document embeddings.
7. Performed semantic search successfully.
8. Applied multiple metadata filter conditions.
9. Tested payload index creation and documented the local-mode limitation.
10. Verified stable-ID upsert without duplicates.
11. Deleted records using metadata filters and restored the original collection.
12. Studied the differences between pgvector and Qdrant.

Task 3 completed successfully.