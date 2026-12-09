import json
import math
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "dataset.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "document_classifier.joblib"
METADATA_PATH = PROJECT_ROOT / "models" / "training_metadata.json"


def train_model() -> dict:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            "dataset.csv is missing. Add labelled PDFs to the three dataset category folders, "
            "then run python -m src.dataset_builder."
        )

    dataframe = pd.read_csv(DATASET_PATH)
    required_columns = {"extracted_text", "category"}
    if not required_columns.issubset(dataframe.columns):
        raise ValueError("dataset.csv must contain extracted_text and category columns.")

    dataframe = dataframe.dropna(subset=["extracted_text", "category"])
    if dataframe.empty:
        raise ValueError(
            "dataset.csv contains no labeled documents. Add PDFs to each dataset category folder "
            "and rebuild the dataset."
        )
    counts = dataframe["category"].value_counts()
    if (counts < 2).any():
        raise ValueError("Every category needs at least 2 documents for a split.")

    test_size = math.ceil(len(dataframe) * 0.20)
    training_size = len(dataframe) - test_size
    if test_size < len(counts) or training_size < len(counts):
        raise ValueError(
            "The dataset is too small for a stratified 80/20 split across all categories. "
            "Add at least 11 documents overall and include every category."
        )

    X = dataframe["extracted_text"]
    y = dataframe["category"]
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english"),
            ),
            (
                "classifier",
                LogisticRegression(max_iter=1000, class_weight="balanced"),
            ),
        ]
    )
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    accuracy = float(accuracy_score(y_test, predictions))
    labels = sorted(y.unique())
    matrix = confusion_matrix(y_test, predictions, labels=labels)
    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        zero_division=0,
        output_dict=True,
    )

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)

    metadata = {
        "model_name": "TF-IDF Logistic Regression Document Classifier",
        "training_date": datetime.now(timezone.utc).isoformat(),
        "categories": labels,
        "dataset_size": int(len(dataframe)),
        "training_size": int(len(X_train)),
        "testing_size": int(len(X_test)),
        "accuracy": accuracy,
        "confusion_matrix": matrix.tolist(),
        "classification_report": report,
        "scikit_learn_version": sklearn.__version__,
    }
    if "filename" in dataframe.columns and dataframe["filename"].str.startswith(
        "synthetic_demo_"
    ).any():
        metadata["dataset_notice"] = (
            "Contains synthetic development samples; evaluation metrics are not "
            "representative of real-world document classification."
        )
        print(
            "WARNING: Synthetic demo samples are included; do not treat these metrics "
            "as real-world performance."
        )
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"Training dataset size: {len(X_train)}")
    print(f"Testing dataset size: {len(X_test)}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Confusion matrix labels: {labels}")
    print(matrix)
    print("Classification report:")
    print(classification_report(y_test, predictions, labels=labels, zero_division=0))
    print(f"Model saved to: {MODEL_PATH}")
    return metadata


if __name__ == "__main__":
    train_model()
