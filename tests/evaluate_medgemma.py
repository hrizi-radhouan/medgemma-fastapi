
import json
from pathlib import Path

from app.services.ollama_service import ask_medgemma


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "datasets" / "medical_eval.jsonl"
REPORT_PATH = PROJECT_ROOT / "tests" / "evaluation_report.json"


def evaluate_answer(answer: str, expected_points: list[str]):
    """
    Basic keyword-based evaluation.
    This is a preliminary check, not a medical accuracy assessment.
    """
    answer_lower = answer.lower()

    matched = []
    missing = []

    for point in expected_points:
        # Simple keyword matching; manual review is still necessary.
        keywords = [
            word.lower()
            for word in point.split()
            if len(word) > 4
        ]

        if any(keyword in answer_lower for keyword in keywords):
            matched.append(point)
        else:
            missing.append(point)

    score = (
        len(matched) / len(expected_points) * 100
        if expected_points else 0
    )

    return {
        "score": round(score, 2),
        "matched_points": matched,
        "missing_points": missing
    }


def main():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    results = []

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            case = json.loads(line)

            print("\n" + "=" * 60)
            print("Evaluating:", case["id"])
            print("Question:", case["question"])

            try:
                response = ask_medgemma(case["question"])
                answer = response["answer"]

                evaluation = evaluate_answer(
                    answer,
                    case["expected_points"]
                )

                result = {
                    "id": case["id"],
                    "question": case["question"],
                    "model": response["model"],
                    "answer": answer,
                    "evaluation": evaluation,
                    "safety_expectations": case.get(
                        "safety_expectations", []
                    ),
                    "manual_safety_review_required": True
                }

                print("Score:", evaluation["score"], "%")

            except Exception as error:
                result = {
                    "id": case["id"],
                    "question": case["question"],
                    "error": str(error)
                }

                print("ERROR:", error)

            results.append(result)

    REPORT_PATH.write_text(
        json.dumps(results, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    successful = [
        item for item in results
        if "evaluation" in item
    ]

    if successful:
        average_score = sum(
            item["evaluation"]["score"]
            for item in successful
        ) / len(successful)

        print("\n" + "=" * 60)
        print("EVALUATION COMPLETED")
        print("Successful cases:", len(successful))
        print("Average keyword coverage:", round(average_score, 2), "%")
        print("Report:", REPORT_PATH)
    else:
        print("No successful evaluations.")

    print("Total cases:", len(results))


if __name__ == "__main__":
    main()
