
import json
from pathlib import Path

file_path = Path("evaluation/gold_questions.json")

with file_path.open("r", encoding="utf-8") as file:
    questions = json.load(file)

page_mapping = {
    1: [1],
    2: [1],
    3: [4],
    4: [3],
    5: [3],
    6: [2],
    7: [3],
    8: [3],
    9: [4],
    10: [2, 5],
    11: [2, 3],
    12: [2],
    13: [2],
    14: [4, 5],
    15: [5],
    16: [5],
    17: [],
    18: [],
    19: [],
    20: []
}

for question in questions:

    question_id = question["id"]

    question["source_pages"] = page_mapping[question_id]

    # Replace Q20 because the paper mentions four common crops.
    if question_id == 20:
        question["question"] = (
            "What percentage of water savings was achieved "
            "after implementing TechFarm Nexus?"
        )
        question["gold_answer"] = (
            "The document does not provide a measured "
            "percentage of water savings achieved."
        )

with file_path.open("w", encoding="utf-8") as file:
    json.dump(questions, file, indent=4, ensure_ascii=False)

print("Gold questions updated successfully!")

for question in questions:
    print(
        f"Q{question['id']}: "
        f"Pages = {question['source_pages']}"
    )
