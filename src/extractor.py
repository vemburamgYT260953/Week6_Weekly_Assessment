
from pathlib import Path
import pymupdf
from docx import Document
import json

BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_DIR = BASE_DIR / "documents"
OUTPUT_DIR = BASE_DIR / "data" / "extracted"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_pdf(file_path):
    """Extract text from each PDF page."""
    results = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if text:
                results.append({
                    "source": file_path.name,
                    "page": page_number,
                    "text": text,
                    "doc_type": "pdf"
                })

    return results


def extract_docx(file_path):
    """Extract text from a Word document."""
    doc = Document(file_path)

    paragraphs = [
        paragraph.text.strip()
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    ]

    return [{
        "source": file_path.name,
        "page": None,
        "text": "\n".join(paragraphs),
        "doc_type": "docx"
    }]


def extract_txt(file_path):
    """Extract text from a plain text document."""
    text = file_path.read_text(encoding="utf-8").strip()

    return [{
        "source": file_path.name,
        "page": None,
        "text": text,
        "doc_type": "txt"
    }]


def extract_document(file_path):
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    elif extension == ".docx":
        return extract_docx(file_path)

    elif extension == ".txt":
        return extract_txt(file_path)

    else:
        print("Unsupported file:", file_path.name)
        return []


def extract_all_documents():
    all_documents = []

    supported_extensions = {".pdf", ".docx", ".txt"}

    for file_path in sorted(DOCUMENT_DIR.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            print(f"\nExtracting: {file_path.name}")

            extracted = extract_document(file_path)
            all_documents.extend(extracted)

            print("Extracted sections/pages:", len(extracted))

    return all_documents

def save_extracted_documents(documents):
    output_file = OUTPUT_DIR / "documents.jsonl"

    with output_file.open("w", encoding="utf-8") as file:
        for item in documents:
            file.write(json.dumps(item, ensure_ascii=False) + "\n")

    print("\nSaved extracted documents to:", output_file)
    print("Total JSONL records:", len(documents))


if __name__ == "__main__":
    documents = extract_all_documents()
    save_extracted_documents(documents)

    print("\n========== EXTRACTION SUMMARY ==========")
    print("Total extracted records:", len(documents))

    for item in documents:
        print("\nSource:", item["source"])
        print("Page:", item["page"])
        print("Document type:", item["doc_type"])
        print("Text length:", len(item["text"]))
        print("Extracted text:")
        print(item["text"][:300])

    print("\nDocument extraction completed successfully!")


