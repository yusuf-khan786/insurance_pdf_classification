from pathlib import Path
import hashlib

import pandas as pd

from src.pdf_extractor import PDFExtractionError, extract_text_from_pdf
from src.text_preprocessor import preprocess_text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = PROJECT_ROOT / "dataset"
OUTPUT_FILE = PROJECT_ROOT / "dataset.csv"
VALID_CATEGORIES = {"health_insurance", "loan_agreement", "vehicle_insurance"}


def build_dataset(dataset_root: Path = DATASET_ROOT) -> pd.DataFrame:
    records: list[dict[str, str]] = []
    seen_hashes: set[str] = set()

    if not dataset_root.exists():
        raise FileDataError("The dataset directory does not exist.")

    for category_dir in sorted(dataset_root.iterdir()):
        if not category_dir.is_dir():
            continue
        if category_dir.name not in VALID_CATEGORIES:
            print(f"Skipping unrecognized category folder: {category_dir.name}")
            continue

        pdf_files = sorted(category_dir.glob("*.pdf"))
        print(f"{category_dir.name}: {len(pdf_files)} PDF file(s)")
        for pdf_path in pdf_files:
            try:
                extracted = extract_text_from_pdf(pdf_path)
                cleaned = preprocess_text(extracted)
                if not cleaned:
                    print(f"Skipping empty processed text: {pdf_path.name}")
                    continue

                content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
                if content_hash in seen_hashes:
                    print(f"Skipping duplicate content: {pdf_path.name}")
                    continue
                seen_hashes.add(content_hash)
                records.append(
                    {
                        "filename": pdf_path.name,
                        "category": category_dir.name,
                        "extracted_text": cleaned,
                    }
                )
            except PDFExtractionError as exc:
                print(f"Skipping {pdf_path.name}: {exc}")

    dataframe = pd.DataFrame(records, columns=["filename", "category", "extracted_text"])
    if dataframe.empty:
        raise ValueError(
            "No valid PDF documents were found. Add PDFs to dataset\\health_insurance, "
            "dataset\\loan_agreement, and dataset\\vehicle_insurance, then rerun."
        )

    dataframe.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"Dataset shape: {dataframe.shape}")
    print("Category distribution:")
    print(dataframe["category"].value_counts())
    print(f"Missing values:\n{dataframe.isna().sum()}")
    print(f"Saved dataset to: {OUTPUT_FILE}")
    return dataframe


class FileDataError(ValueError):
    pass


if __name__ == "__main__":
    build_dataset()
