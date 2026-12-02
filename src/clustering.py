from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans

headlines = [
    "Machine learning improves prediction accuracy.",
    "Deep learning uses neural networks.",
    "Artificial intelligence automates tasks.",
    "Python is used for software development.",
    "Java is a programming language.",
    "Developers write code using Python.",
    "Cloud computing provides virtual servers.",
    "Amazon AWS offers cloud infrastructure.",
    "Microsoft Azure provides cloud services.",
    "Vector databases store embeddings."
]

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

embeddings = model.encode(headlines)

kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)

labels = kmeans.fit_predict(embeddings)

cluster_names = {
    0: "Programming Languages",
    1: "Cloud Technologies",
    2: "AI, Machine Learning and Vector Databases"
}

print("========== K-MEANS CLUSTERING ==========")

for cluster_id in range(3):
    print(f"\nCluster {cluster_id}: {cluster_names[cluster_id]}")

    for index, label in enumerate(labels):
        if label == cluster_id:
            print("-", headlines[index])

print("\nTotal clusters:", len(set(labels)))
print("K-Means clustering completed!")

