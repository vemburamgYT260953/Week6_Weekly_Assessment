
from embeddings import generate_local_embeddings
from similarity import generate_similarity_matrix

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

if __name__ == "__main__":
    model, embeddings, elapsed = generate_local_embeddings(sentences)

    matrix = generate_similarity_matrix(embeddings)

    print("\n========== SEMANTIC SIMILARITY DEMO ==========")

    sentence_a = "Physicians treat ill individuals."
    sentence_b = "Doctors provide medical care."

    demo_embeddings = model.encode([sentence_a, sentence_b])

    demo_score = generate_similarity_matrix(demo_embeddings)[0, 1]

    print("\nSentence A:", sentence_a)
    print("Sentence B:", sentence_b)
    print(f"Semantic similarity: {demo_score:.4f}")

    words_a = set(sentence_a.lower().replace(".", "").split())
    words_b = set(sentence_b.lower().replace(".", "").split())

    print("Common words:", words_a.intersection(words_b))

    print("\n========== TOP 3 SIMILAR SENTENCE PAIRS ==========")

    pairs = []

    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            pairs.append((matrix[i, j], sentences[i], sentences[j]))

    pairs.sort(key=lambda item: item[0], reverse=True)

    for rank, (score, sentence1, sentence2) in enumerate(pairs[:3], start=1):
        print(f"\nRank {rank} | Similarity: {score:.4f}")
        print("Sentence 1:", sentence1)
        print("Sentence 2:", sentence2)

    print("\nMatrix shape:", matrix.shape)
    print("\nSimilarity matrix generated successfully!")

