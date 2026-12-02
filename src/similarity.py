
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def manual_cosine_similarity(vector_a, vector_b):
    """
    Calculate cosine similarity manually.
    """

    vector_a = np.array(vector_a)
    vector_b = np.array(vector_b)

    dot_product = np.dot(vector_a, vector_b)

    magnitude_a = np.linalg.norm(vector_a)
    magnitude_b = np.linalg.norm(vector_b)

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def generate_similarity_matrix(embeddings):
    """
    Generate cosine similarity matrix for all embeddings.
    """

    matrix = cosine_similarity(embeddings)

    print("\n========== SIMILARITY MATRIX ==========")
    print(np.round(matrix, 3))

    return matrix



if __name__ == "__main__":

    test_cases = [
        ([1, 2, 3], [2, 4, 6]),
        ([1, 0], [0, 1]),
        ([1, 0], [-1, 0])
    ]

    print("========== MANUAL COSINE SIMILARITY ==========")

    for vector_a, vector_b in test_cases:

        manual_score = manual_cosine_similarity(
            vector_a, vector_b
        )

        sklearn_score = cosine_similarity(
            [vector_a], [vector_b]
        )[0][0]

        print("\nVector A:", vector_a)
        print("Vector B:", vector_b)

        print("Manual result:", round(manual_score, 4))
        print("Scikit-learn result:", round(sklearn_score, 4))

        print("Difference:", round(
            abs(manual_score - sklearn_score), 8
        ))

    print("\nCosine similarity tests completed!")
