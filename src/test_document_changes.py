
import hashlib
import json
from pathlib import Path
import uuid

BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENT_FILE = BASE_DIR / "documents" / "python_programming.txt"
BACKUP_FILE = BASE_DIR / "documents" / "python_programming_backup.txt"

NAMESPACE = uuid.NAMESPACE_URL


def load_text(path):
    return path.read_text(encoding="utf-8")


def create_chunks(text, source):
    chunks = []

    # Each non-empty line is treated as a separate text unit.
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    for index, line in enumerate(lines):
        content_hash = hashlib.sha256(
            line.encode("utf-8")
        ).hexdigest()

        unique_value = f"{source}|{index}|{content_hash}"

        chunk_id = str(
            uuid.uuid5(NAMESPACE, unique_value)
        )

        chunks.append({
            "chunk_id": chunk_id,
            "chunk_index": index,
            "text": line
        })

    return chunks


def main():
    original_text = load_text(BACKUP_FILE)

    original_chunks = create_chunks(
        original_text,
        "python_programming.txt"
    )

    updated_text = original_text.replace(
        "Variables store information and functions organize reusable code.",
        "Variables hold information and functions organize reusable code."
    )

    if updated_text == original_text:
        print("ERROR: Target paragraph was not found.")
        return

    DOCUMENT_FILE.write_text(
        updated_text,
        encoding="utf-8"
    )

    updated_chunks = create_chunks(
        updated_text,
        "python_programming.txt"
    )

    original_ids = {
        chunk["chunk_id"] for chunk in original_chunks
    }

    updated_ids = {
        chunk["chunk_id"] for chunk in updated_chunks
    }

    unchanged_ids = original_ids & updated_ids
    old_ids = original_ids - updated_ids
    new_ids = updated_ids - original_ids

    print("\n========== DOCUMENT CHANGE DETECTION ==========")
    print("Original chunks:", len(original_chunks))
    print("Updated chunks:", len(updated_chunks))
    print("Unchanged IDs:", len(unchanged_ids))
    print("Old IDs affected:", len(old_ids))
    print("New IDs generated:", len(new_ids))

    print(
        "\nOnly affected chunk IDs changed:",
        len(old_ids) == len(new_ids) and len(unchanged_ids) > 0
    )


if __name__ == "__main__":
    main()
