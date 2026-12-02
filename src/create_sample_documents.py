
from pathlib import Path
import pymupdf
from docx import Document

BASE_DIR = Path(__file__).resolve().parent.parent
DOC_DIR = BASE_DIR / "documents"

DOC_DIR.mkdir(exist_ok=True)


def create_pdf(filename, title, sections):
    sections = sections * 16
    doc = pymupdf.open()
    page = doc.new_page()

    y = 60
    page.insert_text((50, y), title, fontsize=20)
    y += 40

    for heading, content in sections:
        if y > 650:
            page = doc.new_page()
            y = 60

        page.insert_text((50, y), heading, fontsize=14)
        y += 25

        for line in content:
            if y > 750:
                page = doc.new_page()
                y = 60

            page.insert_text((50, y), line, fontsize=10)
            y += 18

        y += 20

    output = DOC_DIR / filename
    doc.save(output)
    doc.close()
    print("Created:", output.name)


def create_word(filename, title, sections):
    sections = sections * 16
    doc = Document()
    doc.add_heading(title, 0)

    for heading, paragraphs in sections:
        doc.add_heading(heading, level=1)

        for paragraph in paragraphs:
            doc.add_paragraph(paragraph)

    output = DOC_DIR / filename
    doc.save(output)
    print("Created:", output.name)


def create_text(filename, title, sections):
    sections = sections * 16
    lines = [title, "=" * len(title)]

    for heading, paragraphs in sections:
        lines.append("")
        lines.append(heading)
        lines.append("-" * len(heading))
        lines.extend(paragraphs)

    output = DOC_DIR / filename
    output.write_text("\n".join(lines), encoding="utf-8")
    print("Created:", output.name)


if __name__ == "__main__":

    create_pdf(
        "machine_learning.pdf",
        "Machine Learning Fundamentals",
        [
            ("Introduction", [
                "Machine learning enables computers to learn patterns from data.",
                "It is widely used in prediction, classification and automation.",
                "Training data helps models identify relationships and patterns."
            ]),
            ("Supervised Learning", [
                "Supervised learning uses labeled training examples.",
                "Classification predicts categories while regression predicts values.",
                "Model performance is measured using suitable evaluation metrics."
            ]),
            ("Unsupervised Learning", [
                "Unsupervised learning discovers hidden patterns in unlabeled data.",
                "Clustering groups similar data points together.",
                "Dimensionality reduction simplifies complex datasets."
            ])
        ]
    )

    create_pdf(
        "cloud_computing.pdf",
        "Cloud Computing Fundamentals",
        [
            ("Introduction", [
                "Cloud computing delivers computing resources over the internet.",
                "Organizations can rent servers, storage and networking services.",
                "Cloud services reduce the need to maintain physical infrastructure."
            ]),
            ("Cloud Service Models", [
                "Infrastructure as a Service provides virtual machines and storage.",
                "Platform as a Service provides an application development platform.",
                "Software as a Service delivers applications through the internet."
            ]),
            ("Cloud Security", [
                "Identity and access management controls user permissions.",
                "Encryption protects information during storage and transmission.",
                "Monitoring helps identify suspicious activity and security incidents."
            ])
        ]
    )

    create_word(
        "artificial_intelligence.docx",
        "Artificial Intelligence",
        [
            ("Introduction", [
                "Artificial intelligence enables machines to perform tasks that normally require human intelligence.",
                "Common applications include recommendation systems, speech recognition and computer vision."
            ]),
            ("Natural Language Processing", [
                "Natural language processing helps computers understand human language.",
                "Text classification, sentiment analysis and chatbots are common NLP applications."
            ]),
            ("Deep Learning", [
                "Deep learning uses neural networks with multiple layers.",
                "It is useful for image recognition, speech processing and complex pattern detection."
            ])
        ]
    )

    create_text(
        "python_programming.txt",
        "Python Programming Guide",
        [
            ("Python Basics", [
                "Python is a high-level programming language.",
                "Variables store information and functions organize reusable code."
            ]),
            ("Data Structures", [
                "Lists store ordered collections of elements.",
                "Dictionaries store information using key-value pairs.",
                "Tuples are immutable ordered collections."
            ]),
            ("File Handling", [
                "Python can read and write text files.",
                "The pathlib library provides convenient filesystem operations."
            ])
        ]
    )

    create_text(
        "database_systems.txt",
        "Database Systems Guide",
        [
            ("Introduction", [
                "A database stores and organizes structured information.",
                "Database management systems support data retrieval and modification."
            ]),
            ("Relational Databases", [
                "Relational databases organize information into tables.",
                "SQL is used to query and manage relational data.",
                "Primary keys uniquely identify records."
            ]),
            ("Vector Databases", [
                "Vector databases store numerical embeddings.",
                "Similarity search retrieves items with related meanings.",
                "Metadata filtering narrows search results using stored attributes."
            ])
        ]
    )

    print("\nAll five sample documents created successfully!")

