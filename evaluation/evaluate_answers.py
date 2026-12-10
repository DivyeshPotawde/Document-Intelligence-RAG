
import csv
import json
import time
from pathlib import Path

from app.services.rag_service import generate_answer

QUESTIONS_PATH = Path("evaluation/gold_questions.json")
RESULTS_PATH = Path("evaluation/evaluation_results.csv")


def evaluate_all_questions():

    with QUESTIONS_PATH.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    print("\nTECHFARM NEXUS - ANSWER EVALUATION")
    print("=" * 60)

    for question in questions:

        question_id = question["id"]
        category = question["category"]
        question_text = question["question"]
        gold_answer = question["gold_answer"]
        gold_pages = question["source_pages"]

        print(f"\nEvaluating Question {question_id}/20...")
        print(question_text)

        try:
            response = generate_answer(question_text)

            generated_answer = response["answer"]
            retrieved_pages = response["sources"]

            # Check whether a correct source page was retrieved
            if category == "unanswerable":
                page_match = "N/A"
            else:
                page_match = bool(
                    set(gold_pages) & set(retrieved_pages)
                )

            # Check whether the chatbot refused to invent an answer
            if category == "unanswerable":
                refusal_detected = (
                    "not available in the document"
                    in generated_answer.lower()
                )
            else:
                refusal_detected = "N/A"

            results.append({
                "question_id": question_id,
                "category": category,
                "question": question_text,
                "gold_answer": gold_answer,
                "generated_answer": generated_answer,
                "gold_pages": "|".join(map(str, gold_pages)),
                "retrieved_pages": "|".join(map(str, retrieved_pages)),
                "page_match": page_match,
                "refusal_detected": refusal_detected,
                "manual_answer_review": ""
            })

            print("Generated answer:")
            print(generated_answer)
            print("Retrieved pages:", retrieved_pages)

        except Exception as e:
            print(f"Error evaluating question {question_id}: {e}")

            results.append({
                "question_id": question_id,
                "category": category,
                "question": question_text,
                "gold_answer": gold_answer,
                "generated_answer": f"ERROR: {e}",
                "gold_pages": "|".join(map(str, gold_pages)),
                "retrieved_pages": "",
                "page_match": "ERROR",
                "refusal_detected": "ERROR",
                "manual_answer_review": ""
            })

        time.sleep(2)

    fieldnames = [
        "question_id",
        "category",
        "question",
        "gold_answer",
        "generated_answer",
        "gold_pages",
        "retrieved_pages",
        "page_match",
        "refusal_detected",
        "manual_answer_review"
    ]

    with RESULTS_PATH.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 60)
    print("EVALUATION COMPLETED")
    print(f"Questions processed: {len(results)}/20")
    print(f"Results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    evaluate_all_questions()
