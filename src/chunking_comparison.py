
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "extracted"

FILES = {
    "Fixed-size (128 tokens)": DATA_DIR / "fixed_chunks.jsonl",
    "Sentence-based (128 tokens)": DATA_DIR / "sentence_chunks.jsonl",
    "Recursive (512 characters)": DATA_DIR / "recursive_chunks.jsonl"
}


def count_chunks(file_path):
    with file_path.open("r", encoding="utf-8") as file:
        return sum(1 for line in file if line.strip())


def main():
    print("\n========== CHUNKING METHOD COMPARISON ==========")
    print(f"{'Method':<35} {'Total Chunks':>15}")
    print("-" * 52)

    for method, file_path in FILES.items():
        total = count_chunks(file_path)
        print(f"{method:<35} {total:>15}")

    print("\nComparison completed successfully!")


if __name__ == "__main__":
    main()
