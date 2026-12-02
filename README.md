Local Embedding Model vs API Embedding Model

1. Local model: "all-MiniLM-L6-v2" generates 384-dimensional embeddings and runs locally using the Sentence Transformers library.
2. API model: Cloud embedding APIs such as OpenAI's "text-embedding-3-small" can generate 1536-dimensional embeddings.
3. Performance: Local inference requires downloading and running the model, while API inference requires an internet connection and an API request.
4. Cost and privacy: Local models can avoid per-request API charges and keep text on the local machine; API usage may involve usage costs and sending text to an external provider.

Assessment note: The API output in this project is simulated using random NumPy vectors. It is not a real OpenAI API response, so its timing and embedding quality must not be compared with real API inference.

-----------------------------------------------------------------------------------------------------------

Week 6 – Task 2: Chunking, Metadata, Stable IDs and Retrieval Evaluation

1. Objective

Build a document-processing and retrieval pipeline that supports multiple chunking strategies, metadata extraction, deterministic chunk IDs, document change detection, and semantic retrieval evaluation.

2. Technologies Used

- Python 3.12
- Sentence Transformers
- all-MiniLM-L6-v2
- LangChain Text Splitters
- tiktoken
- NumPy
- scikit-learn
- PyMuPDF
- python-docx
- tqdm
- JSONL

3. Project Implementation

A. Document Extraction

- Extracted text from PDF, DOCX and TXT documents.
- Preserved PDF page information.
- Saved extracted records in JSONL format.

B. Chunking Strategies

Implemented three chunking methods:

1. Fixed-size chunking – 128 tokens with 20-token overlap.
2. Sentence-based chunking – groups complete sentences.
3. Recursive character chunking – 512 characters with 50-character overlap.

Strategy| Total chunks
Fixed-size| 67
Sentence-based| 63
Recursive| 108

C. Metadata Extraction

Each chunk stores:

- Source filename
- Page number
- Document type
- Chunk index
- Section heading
- Creation date
- Token information

D. Stable Chunk IDs

- Generated deterministic UUID5 identifiers.
- Verified IDs remain identical across repeated runs.
- Verified all generated IDs are unique.

E. Stable Upsert Testing

Used an in-memory dictionary to simulate upserts.

Test| Result
Initial records| 0
After first indexing| 67
After second indexing| 67
Duplicate records| 0

Note: This test demonstrates upsert behavior in memory, not a persistent vector database.

F. Document Change Detection

Used content-aware identifiers with SHA256 hashes.

Result| Count
Original chunks| 210
Updated chunks| 210
Unchanged IDs| 194
Old IDs affected| 16
New IDs generated| 16

Result: Only affected chunk IDs changed.

G. Chunk Size Retrieval Experiment

Compared four chunk sizes using all-MiniLM-L6-v2 embeddings.

- 128 tokens
- 256 tokens
- 512 tokens
- 1024 tokens

Embedding dimension: 384

Evaluated 10 questions using cosine similarity.

Chunk size| Chunks| Correct| Hit rate
128| 32| 10/10| 100%
256| 16| 10/10| 100%
512| 16| 10/10| 100%
1024| 16| 10/10| 100%

Note: Evaluation measures document-level relevance across two PDFs whose pages contain repeated content. It does not establish unique page-level retrieval accuracy.

4. Final Conclusion

Successfully implemented document extraction, multiple chunking strategies, metadata enrichment, stable identifiers, content-change detection and semantic retrieval evaluation.

All four tested chunk sizes achieved a 100% document-level hit rate on the 10-question evaluation dataset.

The 128-token configuration produced more granular chunks, while the larger configurations produced fewer chunks for this small corpus.