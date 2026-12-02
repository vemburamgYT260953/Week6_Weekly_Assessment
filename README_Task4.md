
# Week 6 - Task 4: Semantic Search API and Evaluation

## 1. Project Overview

This project implements a document semantic search API using:

- Python 3.12
- FastAPI
- Qdrant Vector Database
- Sentence Transformers
- all-MiniLM-L6-v2 embedding model
- Pydantic
- Pytest

The application converts document text and search queries into 384-dimensional embeddings and retrieves relevant document chunks using cosine similarity.

## 2. Architecture

1. Documents are uploaded through the FastAPI endpoint.
2. The document extractor reads PDF, DOCX and TXT files.
3. Text is divided into chunks using fixed-size chunking.
4. The Sentence Transformer model generates embeddings.
5. Embeddings and metadata are stored in Qdrant.
6. Search queries are converted into embeddings.
7. Qdrant retrieves the most relevant document chunks.
8. The API returns source, page, section, similarity score and text.

The embedding model is loaded once per API process and reused by search and document indexing.

## 3. Project Structure

```text
Week6_Weekly_Assessment/
|
+-- api/
|   +-- main.py
|   +-- auth.py
|   +-- schemas.py
|
+-- src/
|   +-- search.py
|   +-- vector_store.py
|   +-- extractor.py
|   +-- chunker.py
|   +-- metadata.py
|   +-- evaluation.py
|
+-- tests/
|   +-- test_api.py
|
+-- data/
|   +-- evaluation/
|   |   +-- evaluation_queries.json
|   +-- qdrant_storage/
|   +-- extracted/
|
+-- documents/
|   +-- uploads/
|
+-- results/
|   +-- task4/
|       +-- evaluation_results.json
|
+-- README_Task4.md
```

## 4. Installation

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install fastapi uvicorn qdrant-client sentence-transformers python-multipart pytest httpx
```

## 5. Configure API Key

Set an API key in PowerShell:

```powershell
$env:API_KEY = "Week6SecureKey2026"
```

The API uses the `X-API-Key` request header to authenticate protected endpoints.

The API key should be configured through an environment variable and should not be committed to GitHub.

## 6. Run the API

From the project root:

```powershell
uvicorn api.main:app --reload
```

API base URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 7. API Endpoints

### GET /health

Checks API and Qdrant collection status.

Example response:

```json
{
    "status": "healthy",
    "collection": "weekly_documents",
    "total_points": 67
}
```

The point count can increase after documents are uploaded.

### POST /search

Searches documents using semantic similarity.

Authentication header:

```text
X-API-Key: Week6SecureKey2026
```

Example request:

```json
{
    "query": "How does machine learning work?",
    "top_k": 5,
    "doc_type": "pdf",
    "min_score": 0.60
}
```

Parameters:

- query: Search question.
- top_k: Number of results, from 1 to 20.
- doc_type: Optional document type filter.
- min_score: Optional minimum similarity score from 0 to 1.

Example response structure:

```json
{
    "query": "How does machine learning work?",
    "total_results": 1,
    "results": [
        {
            "source": "machine_learning.pdf",
            "page": 1,
            "section": "Introduction",
            "score": 0.75,
            "text": "Retrieved document text..."
        }
    ]
}
```

Scores and returned text depend on the actual query and indexed documents.

### POST /documents

Uploads and indexes PDF, DOCX and TXT documents.

Use multipart/form-data with the field name:

```text
file
```

Example PowerShell command:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/documents" `
  -H "X-API-Key: $env:API_KEY" `
  -F "file=@sample.txt"
```

The API extracts text, generates chunks and embeddings, and stores them in Qdrant.

## 8. Authentication

Protected endpoints:

- POST /search
- POST /documents

Authentication uses the `X-API-Key` header.

Missing or incorrect keys return HTTP 401.

The health endpoint is publicly accessible.

## 9. Retrieval Evaluation

Evaluation dataset:

```text
data/evaluation/evaluation_queries.json
```

Dataset details:

- Total queries: 15
- Expected source and page information included.
- Five source documents represented.

Evaluation metrics:

- Hit@1: Relevant result appears at rank 1.
- Hit@3: Relevant result appears within the first 3 results.
- Hit@5: Relevant result appears within the first 5 results.
- MRR: Mean Reciprocal Rank of the first relevant result.

### Configuration A

Settings:

- top_k = 5
- No minimum similarity threshold.

Actual results:

| Metric | Score |
|---|---:|
| Hit@1 | 1.0000 |
| Hit@3 | 1.0000 |
| Hit@5 | 1.0000 |
| MRR | 1.0000 |

### Configuration B

Settings:

- top_k = 5
- Minimum similarity score = 0.60.

Actual results:

| Metric | Score |
|---|---:|
| Hit@1 | 0.5333 |
| Hit@3 | 0.5333 |
| Hit@5 | 0.5333 |
| MRR | 0.5333 |

### Evaluation Comparison

Configuration A performed better on this evaluation dataset.

The 0.60 minimum similarity threshold excluded relevant results for several queries. This demonstrates that an overly restrictive score threshold can reduce retrieval recall.

Run the evaluation:

```powershell
python -m src.evaluation
```

The report is saved to:

```text
results/task4/evaluation_results.json
```

## 10. API Testing

Run all six API tests:

```powershell
python -m pytest tests/test_api.py -v
```

Actual test results:

| Test | Result |
|---|---|
| Health endpoint | PASSED |
| Search with valid API key | PASSED |
| Search without API key | PASSED |
| Search with invalid API key | PASSED |
| Invalid top_k validation | PASSED |
| Document upload | PASSED |

Final result:

```text
6 passed in 30.43s
```

## 11. Storage and Implementation Notes

- Qdrant uses local persistent storage.
- Collection name: weekly_documents.
- Embedding model: all-MiniLM-L6-v2.
- Vector dimension: 384.
- Similarity metric: Cosine.
- Supported upload formats: PDF, DOCX and TXT.
- Document chunks include source, page, section and document type metadata.

Docker was not available in the development environment, so Qdrant local persistent mode was used instead of a Docker-hosted Qdrant server.

## 12. Evaluation Limitations

- Evaluation uses 15 questions and five source documents.
- PDF source files contain repeated page content, so all eight PDF pages are accepted as expected pages in the evaluation dataset.
- DOCX and TXT extraction does not provide page numbers, so their expected page value is null.
- The evaluation results measure this dataset and should not be interpreted as general production accuracy.
- Configuration B applies its minimum score after retrieving the top five candidates.

## 13. Conclusion

Task 4 implements a semantic document search API with:

- FastAPI search endpoint.
- Qdrant vector retrieval.
- Document upload and indexing.
- API key authentication.
- Health monitoring.
- Retrieval evaluation using Hit@1, Hit@3, Hit@5 and MRR.
- Six passing API tests.

The implementation demonstrates an end-to-end semantic search workflow using embeddings and a vector database.
