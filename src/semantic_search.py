from sentence_transformers import util
from embeddings import generate_local_embeddings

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


def semantic_search(query, model, embeddings, top_k=3):
    query_embedding = model.encode(query, convert_to_tensor=True)

    scores = util.cos_sim(query_embedding, embeddings)[0]

    results = scores.argsort(descending=True)[:top_k]

    print("\nQuery:", query)
    print("\nTop search results:")

    for rank, index in enumerate(results, start=1):
        print(f"\nRank {rank}")
        print("Sentence:", sentences[int(index)])
        print("Similarity:", round(float(scores[index]), 4))


if __name__ == "__main__":
    model, embeddings, elapsed = generate_local_embeddings(sentences)

    queries = [
        "How do computers learn?",
        "Where can I store files online?",
        "How can computers understand human language?"
    ]

    for query in queries:
        semantic_search(query, model, embeddings, top_k=3)

    print("\nSemantic search completed successfully!")