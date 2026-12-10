
from pathlib import Path

from app.services.pdf_service import extract_pdf_pages
from app.services.chunking_service import chunk_pdf_pages


# TechFarm Nexus PDF
PDF_PATH = Path(
    "storage/uploads/47b9382dc169468e8e8c5073f9c1fd65.pdf"
)

# Three chunking configurations
CONFIGURATIONS = [
    {"name": "A", "chunk_size": 500, "chunk_overlap": 50},
    {"name": "B", "chunk_size": 800, "chunk_overlap": 100},
    {"name": "C", "chunk_size": 1000, "chunk_overlap": 150}
]


def run_chunking_experiment():

    print("TECHFARM NEXUS - CHUNKING EXPERIMENT")
    print("=" * 50)

    # Step 1: Extract PDF pages
    pages = extract_pdf_pages(str(PDF_PATH))

    print(f"Total PDF pages: {len(pages)}")

    results = []

    # Step 2: Run all configurations
    for config in CONFIGURATIONS:

        chunks = chunk_pdf_pages(
            pages,
            chunk_size=config["chunk_size"],
            chunk_overlap=config["chunk_overlap"]
        )

        result = {
            "experiment": config["name"],
            "chunk_size": config["chunk_size"],
            "chunk_overlap": config["chunk_overlap"],
            "total_chunks": len(chunks)
        }

        results.append(result)

    # Step 3: Display comparison
    print("\nEXPERIMENT RESULTS")
    print("-" * 50)

    for result in results:
        print(
            f"Experiment {result['experiment']} | "
            f"Size: {result['chunk_size']} | "
            f"Overlap: {result['chunk_overlap']} | "
            f"Total Chunks: {result['total_chunks']}"
        )


if __name__ == "__main__":
    run_chunking_experiment()
