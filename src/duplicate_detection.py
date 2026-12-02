from sentence_transformers import SentenceTransformer, util

complaints = [
    "My internet connection is very slow.",
    "The internet speed is extremely slow.",
    "I cannot log in to my account.",
    "Unable to access my account.",
    "My payment failed during checkout.",
    "The payment transaction was unsuccessful.",
    "My laptop battery is not charging.",
    "The delivery arrived late.",
]

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

embeddings = model.encode(complaints, convert_to_tensor=True)

similarity_matrix = util.cos_sim(embeddings, embeddings)

threshold = 0.60

print("========== DUPLICATE COMPLAINT DETECTION ==========")
print("Similarity threshold:", threshold)

duplicate_count = 0

for i in range(len(complaints)):
    for j in range(i + 1, len(complaints)):
        score = float(similarity_matrix[i][j])

        if score >= threshold:
            duplicate_count += 1

            print(f"\nDuplicate Pair {duplicate_count}")
            print("Complaint 1:", complaints[i])
            print("Complaint 2:", complaints[j])
            print("Similarity:", round(score, 4))

print("\nTotal duplicate pairs:", duplicate_count)
print("\nDuplicate detection completed!")
