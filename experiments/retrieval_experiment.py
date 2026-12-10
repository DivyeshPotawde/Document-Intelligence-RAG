
import json
import csv
import math
from pathlib import Path
import time

from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages
from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding
)


# File paths
PDF_PATH = Path(
    "storage/uploads/47b9382dc169468e8e8c5073f9c1fd65.pdf"
)

QUESTIONS_PATH = Path("evaluation/gold_questions.json")

RESULTS_DIR = Path("experiments/results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

RESULTS_CSV = RESULTS_DIR / "retrieval_results.csv"


# Chunking configurations
CONFIGURATIONS = [
    {"name": "A", "chunk_size": 500, "chunk_overlap": 50},
    {"name": "B", "chunk_size": 800, "chunk_overlap": 100},
    {"name": "C", "chunk_size": 1000, "chunk_overlap": 150}
]

TOP_K = 3


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity between two vectors."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def run_retrieval_experiment():

    print("\nTECHFARM NEXUS - RETRIEVAL EXPERIMENT")
    print("=" * 60)

    # 1. Extract PDF pages
    pages = extract_pdf_pages(str(PDF_PATH))

    print(f"PDF pages loaded: {len(pages)}")

    # 2. Load evaluation questions
    with QUESTIONS_PATH.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    # Only answerable questions are used for hit rate
    answerable_questions = [
        q for q in questions
        if q["category"] != "unanswerable"
    ]

    if not answerable_questions:
        raise ValueError("No answerable questions found.")

    for question in answerable_questions:
        if not question.get("source_pages"):
            raise ValueError(
                f"Source pages missing for question {question['id']}. "
                "Update gold_questions.json first."
            )

    print(
        f"Answerable questions: {len(answerable_questions)}"
    )

    # 3. Generate query embeddings only once
    print("\nGenerating question embeddings...")

    query_vectors = {}

    for question in answerable_questions:
        query_vectors[question["id"]] = generate_query_embedding(
            question["question"]
        )

    all_results = []

    # 4. Run all three configurations
    for config_index, config in enumerate(CONFIGURATIONS):

        print(f"\nRunning Experiment {config['name']}...")

        # Create chunks
        chunks = chunk_pdf_pages(
            pages,
            chunk_size=config["chunk_size"],
            chunk_overlap=config["chunk_overlap"]
        )

        # Generate document embeddings
        texts = [chunk["text"] for chunk in chunks]
        chunk_vectors = generate_embeddings(texts)

        hits = 0

        # 5. Retrieve top 3 chunks for every question
        for question in answerable_questions:

            query_vector = query_vectors[question["id"]]

            scored_chunks = []

            for chunk, chunk_vector in zip(chunks, chunk_vectors):

                score = cosine_similarity(
                    query_vector,
                    chunk_vector
                )

                scored_chunks.append({
                    "page_number": chunk["page_number"],
                    "score": score
                })

            # Sort by similarity score
            scored_chunks.sort(
                key=lambda item: item["score"],
                reverse=True
            )

            top_chunks = scored_chunks[:TOP_K]

            retrieved_pages = sorted({
                chunk["page_number"]
                for chunk in top_chunks
            })

            gold_pages = question["source_pages"]

            # A hit means at least one gold page was retrieved
            hit = bool(
                set(retrieved_pages) & set(gold_pages)
            )

            if hit:
                hits += 1

            all_results.append({
                "experiment": config["name"],
                "question_id": question["id"],
                "category": question["category"],
                "gold_pages": "|".join(map(str, gold_pages)),
                "retrieved_pages": "|".join(
                    map(str, retrieved_pages)
                ),
                "hit": hit
            })

        # 6. Calculate hit rate
        total_questions = len(answerable_questions)
        hit_rate = (hits / total_questions) * 100

        print(f"Total chunks: {len(chunks)}")
        print(f"Successful hits: {hits}/{total_questions}")
        print(f"Retrieval Hit Rate: {hit_rate:.2f}%")

                # Wait to avoid Gemini free-tier rate limits
        if config_index < len(CONFIGURATIONS) - 1:
            print("\nWaiting 65 seconds for API quota reset...")
            time.sleep(65)

    # 7. Save question-level results
    with RESULTS_CSV.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "experiment",
            "question_id",
            "category",
            "gold_pages",
            "retrieved_pages",
            "hit"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(all_results)

    print("\nDetailed results saved to:")
    print(RESULTS_CSV)


if __name__ == "__main__":
    run_retrieval_experiment()
