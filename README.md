Week 6 – Embeddings and Vector Database Assessment

Project Overview

This project demonstrates practical implementations of embeddings, semantic search, document processing, vector databases, approximate nearest neighbor (ANN) search, and REST API development.

The assessment is divided into four tasks, covering the complete workflow from generating text embeddings to building an authenticated document-search API using FastAPI and Qdrant.

Technologies Used

- Python 3.12
- Sentence Transformers
- all-MiniLM-L6-v2
- NumPy
- Pandas
- Scikit-learn
- FAISS
- Qdrant
- FastAPI
- Uvicorn
- PyMuPDF
- python-docx
- pytest
- HTTPX

---

Task 1 – Embeddings and Similarity Search

Objective

Understand text embeddings, calculate similarity between vectors, and implement semantic search and clustering.

Implementation

1. Text Embeddings

Generated text embeddings using the local Sentence Transformers model:

"all-MiniLM-L6-v2"

- Embedding dimension: 384
- Model execution: Local
- Embedding output: Numerical vectors

Also implemented a simulated OpenAI embedding demonstration using 1536-dimensional NumPy vectors. This is a simulation, not a live OpenAI API integration.

2. Cosine Similarity

Implemented cosine similarity to measure the similarity between text embeddings.

Tested:

- Identical vectors
- Orthogonal vectors
- Opposite vectors

Expected similarity values:

- Identical vectors: 1.0
- Orthogonal vectors: 0.0
- Opposite vectors: -1.0

3. Semantic Search

Implemented semantic search using embeddings and cosine similarity.

- Indexed 15 FAQ records.
- Converted questions into embeddings.
- Compared query embeddings with stored embeddings.
- Returned the most relevant results.

4. Duplicate Detection

Implemented duplicate complaint detection using embedding similarity.

- Dataset: 12 complaints
- Generated embeddings for complaint text.
- Calculated similarity scores.
- Identified potentially duplicate complaints.

5. Text Clustering

Implemented K-Means clustering on 30 headlines.

- Algorithm: K-Means
- Number of clusters: 4
- Features: Text embeddings

Task 1 Outcome

Successfully implemented text embeddings, similarity calculations, semantic search, duplicate detection, and text clustering.

---

Task 2 – Document Processing, Chunking and Metadata

Objective

Build a document-processing pipeline that extracts text, splits documents into chunks, attaches metadata, and generates stable chunk identifiers.

Input Documents

The project uses the following documents:

- machine_learning.pdf
- cloud_computing.pdf
- artificial_intelligence.docx
- python_programming.txt
- database_systems.txt

Implementation

1. Document Extraction

Implemented document extraction for:

- PDF using PyMuPDF
- DOCX using python-docx
- TXT using Python file handling

Extracted document content and associated source information.

Total extracted records: 19.

2. Fixed-Size Chunking

Implemented fixed-size chunking.

Configuration:

- Chunk size: 128 tokens
- Overlap: 20 tokens
- Total chunks: 67

3. Sentence-Based Chunking

Implemented sentence-based chunking to preserve sentence boundaries.

- Total sentence chunks: 63

4. Recursive Character Chunking

Implemented recursive character-based splitting.

Configuration:

- Chunk size: 512 characters
- Overlap: 50 characters
- Total chunks: 108

5. Metadata Extraction

Added metadata to document chunks, including:

- Source filename
- Page number
- Chunk index
- Document category
- Chunk content

6. Stable Chunk IDs

Implemented deterministic chunk IDs using UUID5.

The purpose is to generate repeatable identifiers for unchanged chunks.

7. Document Change Detection

Compared original and updated document chunks.

Results:

Metric| Result
Original chunks| 210
Updated chunks| 210
Unchanged IDs| 194
Old IDs affected| 16
New IDs generated| 16

Only affected chunk IDs changed.

8. Chunk Size Retrieval Experiment

Compared different chunk sizes:

- 128 tokens
- 256 tokens
- 512 tokens
- 1024 tokens

The document-level retrieval evaluation returned 10/10 hits for each configuration.

This result measures document-level hits, not unique page-level accuracy.

Task 2 Outcome

Successfully implemented document extraction, multiple chunking strategies, metadata extraction, stable IDs, document change detection, and retrieval experiments.

---

Task 3 – FAISS ANN and Qdrant Vector Database

Objective

Understand approximate nearest neighbor search, compare retrieval performance, and implement vector storage and filtering using Qdrant.

Part A – FAISS Approximate Nearest Neighbor Search

Dataset

- Vectors: 50,000
- Dimensions: 128
- Queries: 100
- Top K: 10

Index Comparison

Compared:

1. Exact search using FAISS IndexFlatL2
2. Approximate search using FAISS HNSW

HNSW Tuning Results

efSearch| Search Time| Recall@10
32| 0.0090 s| 0.435
64| 0.0180 s| 0.612
128| 0.0347 s| 0.793
256| 0.0642 s| 0.907

Exact search time in the recorded experiment: 0.1826 seconds.

At efSearch 256, HNSW achieved approximately 2.84x faster search than exact search in that experiment, with recall@10 of 0.907.

Performance timings may vary depending on hardware and execution conditions.

Part B – Qdrant Vector Database

Implemented Qdrant using local persistent storage because Docker was unavailable in the development environment.

Collection Configuration

Setting| Value
Collection| weekly_documents
Vector dimension| 384
Distance metric| Cosine
Initial points| 67
Storage| Local persistent storage

Implemented Features

- Created Qdrant collection.
- Generated and inserted document embeddings.
- Stored document metadata as payload.
- Implemented semantic vector search.
- Implemented payload filtering.
- Created category and page payload indexes.
- Tested repeated upserts using stable point IDs.
- Tested deletion using payload filters.

Filtering

Tested:

- Category filter: "pdf"
- Page filter: page greater than or equal to 3

Upsert Test

Repeated upsert of the same 67 point IDs maintained the collection count at 67.

Delete Test

Deleted documents from "cloud_computing.pdf".

- Before deletion: 67 points
- After deletion: 51 points
- After reinsertion: 67 points

Qdrant and pgvector Comparison

The project includes a conceptual comparison:

Feature| Qdrant| pgvector
Type| Dedicated vector database| PostgreSQL extension
Vector search| Native| PostgreSQL-based
Metadata filtering| Payload filters| SQL filters
Storage| Vector database| PostgreSQL
Best suited for| Dedicated vector workloads| Applications already using PostgreSQL

No direct pgvector performance benchmark was performed.

Task 3 Outcome

Successfully implemented FAISS exact and approximate search, HNSW tuning, Qdrant collection creation, vector insertion, semantic search, filtering, upsert, and deletion.

---

Task 4 – FastAPI Document Search and Evaluation

Objective

Build a document-search REST API using FastAPI, Qdrant, Sentence Transformers, and API key authentication.

Architecture

The application uses:

1. FastAPI for REST API endpoints.
2. Sentence Transformers for text embeddings.
3. Qdrant for vector storage and retrieval.
4. API key authentication for protected endpoints.
5. Pytest and HTTPX for API testing.

The embedding model is loaded once per API server process and reused for search operations.

API Endpoints

1. Health Check

Endpoint

"GET /health"

Checks API and vector database status.

2. Document Search

Endpoint

"POST /search"

Features:

- Accepts a search query.
- Supports top_k values from 1 to 20.
- Returns relevant document chunks.
- Supports optional document type filtering.
- Supports optional minimum similarity score.

Returned information includes:

- Source
- Page
- Section
- Score
- Text

Authentication: Required.

3. Document Upload

Endpoint

"POST /documents"

Features:

- Accepts document uploads.
- Supports PDF, DOCX, and TXT documents.
- Extracts document content.
- Splits content into chunks.
- Generates embeddings.
- Stores document vectors in Qdrant.

Authentication: Required.

API Key Authentication

Implemented API key authentication using an environment variable.

Example PowerShell configuration:

$env:API_KEY = "your-secret-api-key"

Protected requests use the following header:

X-API-Key: your-secret-api-key

The API validates the supplied key using secure comparison.

Do not commit actual API keys or secrets to GitHub.

Retrieval Evaluation

Created an evaluation dataset containing 15 queries across five source documents.

Compared two retrieval configurations.

Configuration A

- top_k: 5
- min_score: None

Configuration B

- top_k: 5
- min_score: 0.60

Evaluation Results

Metric| Configuration A| Configuration B
Hit@1| 1.0000| 0.5333
Hit@3| 1.0000| 0.5333
Hit@5| 1.0000| 0.5333
MRR| 1.0000| 0.5333

Analysis

Configuration A achieved 100% on all recorded retrieval metrics.

Configuration B achieved lower results because the minimum score threshold excluded relevant results.

Therefore, Configuration A performed better on the current evaluation dataset.

Note: These results are based on 15 evaluation queries and five documents. They should not be interpreted as production-level retrieval accuracy.

Automated Testing

Implemented six API tests using pytest and HTTPX.

Test| Purpose
Health endpoint| Verify API health
Valid API key| Verify authorized search
Missing API key| Verify authentication failure
Invalid API key| Verify authentication failure
Invalid top_k| Verify request validation
Document upload| Verify upload and indexing

Test Results

6 tests passed.

Command:

python -m pytest tests/test_api.py -v

Task 4 Outcome

Successfully implemented an authenticated document-search API, document upload and indexing, retrieval evaluation, and automated API testing.

---

Project Structure

Week6_Weekly_Assessment/
│
├── api/
│   ├── __init__.py
│   ├── auth.py
│   ├── main.py
│   └── schemas.py
│
├── data/
│   ├── evaluation/
│   │   └── evaluation_queries.json
│   └── extracted/
│       ├── chunks_with_ids.jsonl
│       ├── chunks_with_metadata.jsonl
│       ├── documents.jsonl
│       ├── fixed_chunks.jsonl
│       ├── recursive_chunks.jsonl
│       └── sentence_chunks.jsonl
│
├── documents/
│   ├── artificial_intelligence.docx
│   ├── cloud_computing.pdf
│   ├── database_systems.txt
│   ├── machine_learning.pdf
│   └── python_programming.txt
│
├── experiments/
│   ├── ann/
│   └── qdrant/
│
├── results/
│   ├── task3/
│   └── task4/
│
├── src/
│   ├── embeddings.py
│   ├── chunker.py
│   ├── clustering.py
│   ├── evaluation.py
│   ├── extractor.py
│   ├── search.py
│   ├── similarity.py
│   ├── stable_ids.py
│   └── vector_store.py
│
├── tests/
│   ├── test_api.py
│   ├── test_chunker.py
│   ├── test_embeddings.py
│   └── test_vector_store.py
│
├── README.md
├── README_Task3.md
├── README_Task4.md
├── requirements.txt
└── .gitignore

---

Installation and Setup

1. Clone the Repository

git clone https://github.com/vemburamgYT260953/Week6_Weekly_Assessment.git
cd Week6_Weekly_Assessment

2. Create a Virtual Environment

python -m venv venv

Activate it:

.\venv\Scripts\Activate.ps1

3. Install Dependencies

python -m pip install --upgrade pip
pip install -r requirements.txt

4. Initialize Qdrant

This project uses Qdrant local persistent storage.

Initialize the collection:

python experiments/qdrant/qdrant_setup.py

Insert document vectors:

python experiments/qdrant/qdrant_insert.py

5. Configure API Key

$env:API_KEY = "your-secret-api-key"

6. Start FastAPI

uvicorn api.main:app --reload

API base URL:

"http://127.0.0.1:8000"

Interactive API documentation:

"http://127.0.0.1:8000/docs"

Health endpoint:

"http://127.0.0.1:8000/health"

---

Running Experiments

Task 1

python src/embeddings.py
python src/similarity.py
python src/semantic_search.py
python src/duplicate_detection.py
python src/clustering.py

Task 2

python src/extractor.py
python src/chunker.py
python src/sentence_chunker.py
python src/recursive_chunker.py
python src/metadata.py
python src/stable_ids.py
python src/test_document_changes.py
python src/chunk_size_experiment.py

Task 3

Run the ANN experiments:

python experiments/ann/ann_experiment.py
python experiments/faiss_ann_experiment.py

Run Qdrant experiments:

python experiments/qdrant/qdrant_setup.py
python experiments/qdrant/qdrant_insert.py
python experiments/qdrant/qdrant_search.py
python experiments/qdrant/qdrant_filter.py
python experiments/qdrant/qdrant_upsert_delete.py

Task 4

Run the evaluation:

python -m src.evaluation

Run API tests:

python -m pytest tests/test_api.py -v

Run all tests:

python -m pytest -v

---

Key Learnings

Through these four tasks, the project demonstrates practical experience in:

- Text embeddings and vector representations.
- Cosine similarity and semantic search.
- Duplicate detection and K-Means clustering.
- Document extraction and preprocessing.
- Fixed-size, sentence-based, and recursive chunking.
- Metadata extraction and stable chunk identifiers.
- Document change detection.
- FAISS exact and approximate nearest neighbor search.
- HNSW parameter tuning and recall evaluation.
- Qdrant vector storage and payload filtering.
- Vector upsert and deletion operations.
- FastAPI REST API development.
- API key authentication.
- Document upload and indexing.
- Retrieval evaluation using Hit@K and MRR.
- Automated testing with pytest and HTTPX.

Limitations

- OpenAI embedding generation is simulated rather than connected to the live OpenAI API.
- Qdrant was tested using local persistent storage rather than a Docker-based server deployment.
- pgvector comparison is conceptual; no direct performance benchmark was conducted.
- Retrieval evaluation uses a limited dataset of 15 queries and five documents.
- PDF evaluation accepts multiple expected pages because the source PDFs contain repeated content.
- Search timings depend on the execution environment.

GitHub Repository

Repository:
https://github.com/vemburamgYT260953/Week6_Weekly_Assessment

Branch: "main"

Conclusion

The Week 6 assessment successfully demonstrates an end-to-end document embedding and retrieval workflow, starting from text processing and embedding generation and progressing to vector database integration, ANN optimization, and an authenticated FastAPI application.

All four tasks have been implemented, documented, tested where applicable, and submitted to GitHub.