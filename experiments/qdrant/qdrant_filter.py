
from qdrant_client import QdrantClient, models

STORAGE_PATH = "data/qdrant_storage"
COLLECTION_NAME = "weekly_documents"


def create_payload_indexes(client):
    """Create indexes for category and page metadata."""

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="category",
        field_schema=models.PayloadSchemaType.KEYWORD,
        wait=True
    )

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="page",
        field_schema=models.PayloadSchemaType.INTEGER,
        wait=True
    )

    print("\n========== PAYLOAD INDEXES ==========")
    print("Payload index created: category (KEYWORD)")
    print("Payload index created: page (INTEGER)")


def main():
    client = QdrantClient(path=STORAGE_PATH)

    try:
        # Step 1: Create payload indexes
        create_payload_indexes(client)

        # Step 2: Apply metadata filters
        results, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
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
            ),
            limit=20,
            with_payload=True,
            with_vectors=False
        )

        # Step 3: Display matching records
        print("\n========== QDRANT METADATA FILTER ==========")
        print("Filter: category = pdf AND page >= 3")
        print("Matching records returned:", len(results))

        for point in results:
            payload = point.payload

            print("\nSource:", payload["source"])
            print("Page:", payload["page"])
            print("Category:", payload["category"])
            print("Chunk index:", payload["chunk_index"])

        # Step 4: Verify collection count
        info = client.get_collection(COLLECTION_NAME)
        print("\nTotal points in collection:", info.points_count)

    finally:
        client.close()
        print("\nQdrant client closed successfully.")


if __name__ == "__main__":
    main()
