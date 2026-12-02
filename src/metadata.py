
import json
import re
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "extracted" / "fixed_chunks.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "extracted" / "chunks_with_metadata.jsonl"


def detect_section_heading(text):
    lines = text.splitlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Identify likely section headings
        if (
            len(line) < 60
            and not line.endswith((".", "!", "?"))
            and not re.match(r"^\d", line)
        ):
            return line

    return "General"


def describe_chunk(chunk):
    return (
        f"{chunk['source']} | "
        f"Page: {chunk['page'] or 'N/A'} | "
        f"Section: {chunk['section_heading']} | "
        f"Chunk: {chunk['chunk_index']}"
    )


def main():
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            chunk = json.loads(line)

            chunk["section_heading"] = detect_section_heading(
                chunk["text"]
            )
            chunk["created_date"] = date.today().isoformat()

            chunks.append(chunk)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("Saved metadata chunks to:", OUTPUT_FILE)
    print("Total chunks:", len(chunks))

    print("\n========== METADATA EXAMPLES ==========")

    for chunk in chunks[:5]:
        print("\nSource:", chunk["source"])
        print("Page:", chunk["page"])
        print("Section:", chunk["section_heading"])
        print("Created date:", chunk["created_date"])
        print("Chunk index:", chunk["chunk_index"])
        print("Document type:", chunk["doc_type"])
        print("Citation:", describe_chunk(chunk))

    print("\nMetadata generation completed!")


if __name__ == "__main__":
    main()
