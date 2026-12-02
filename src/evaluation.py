
import json
from pathlib import Path

from src.search import search_documents


BASE_DIR = Path(__file__).resolve().parent.parent

EVALUATION_FILE = (
    BASE_DIR / "data" / "evaluation" / "evaluation_queries.json"
)


def load_evaluation_queries():
    """Load the evaluation questions."""

    with open(EVALUATION_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def is_correct(result, expected):
    """Check whether the retrieved source and page are correct."""

    if result.get("source") != expected["expected_source"]:
        return False

    expected_pages = expected["expected_pages"]

    return result.get("page") in expected_pages


def evaluate_configuration(top_k=5, min_score=None):
    """Evaluate retrieval and calculate Hit@1, Hit@3, Hit@5 and MRR."""

    queries = load_evaluation_queries()

    hits = {
        1: 0,
        3: 0,
        5: 0
    }

    reciprocal_ranks = []
    details = []

    for item in queries:

        results = search_documents(
            query=item["query"],
            top_k=top_k,
            min_score=min_score
        )

        first_correct_rank = None

        for rank, result in enumerate(results, start=1):

            if is_correct(result, item):
                first_correct_rank = rank
                break

        # Calculate reciprocal rank.
        if first_correct_rank is None:
            reciprocal_ranks.append(0.0)
        else:
            reciprocal_ranks.append(1.0 / first_correct_rank)

        # Calculate Hit@1, Hit@3 and Hit@5.
        for k in [1, 3, 5]:

            if first_correct_rank is not None:
                if first_correct_rank <= k:
                    hits[k] += 1

        details.append({
            "id": item["id"],
            "query": item["query"],
            "expected_source": item["expected_source"],
            "expected_pages": item["expected_pages"],
            "first_correct_rank": first_correct_rank
        })

    total = len(queries)

    metrics = {
        "top_k": top_k,
        "min_score": min_score,
        "total_queries": total,
        "hit_at_1": round(hits[1] / total, 4),
        "hit_at_3": round(hits[3] / total, 4),
        "hit_at_5": round(hits[5] / total, 4),
        "mrr": round(sum(reciprocal_ranks) / total, 4)
    }

    return metrics, details


def print_query_results(details):

    print("\n========== INDIVIDUAL QUERY RESULTS ==========")

    for item in details:

        print(
            f"Query {item['id']:02d} | "
            f"Correct Rank: {item['first_correct_rank']} | "
            f"Expected Source: {item['expected_source']}"
        )


def main():

    print("\n========== RETRIEVAL EVALUATION ==========")

    # Configuration A: No similarity threshold.
    config_a, details_a = evaluate_configuration(
        top_k=5,
        min_score=None
    )

    print("\nConfiguration A: No score threshold")
    print(json.dumps(config_a, indent=4))

    # Configuration B: Minimum similarity score 0.60.
    config_b, details_b = evaluate_configuration(
        top_k=5,
        min_score=0.60
    )

    print("\nConfiguration B: Minimum score = 0.60")
    print(json.dumps(config_b, indent=4))

    # Display individual query results.
    print_query_results(details_a)

    # Save evaluation report.
    results = {
        "configuration_a": config_a,
        "configuration_b": config_b,
        "details_a": details_a,
        "details_b": details_b
    }

    output_dir = BASE_DIR / "results" / "task4"
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "evaluation_results.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\n========================================")
    print("Evaluation completed.")
    print("Total evaluation queries:", len(details_a))
    print("Report saved to:", report_path)
    print("========================================")


if __name__ == "__main__":
    main()
