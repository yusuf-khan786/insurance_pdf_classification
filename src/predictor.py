import json
from pathlib import Path
from typing import Any

import joblib

from src.text_preprocessor import preprocess_text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "document_classifier.joblib"
METADATA_PATH = PROJECT_ROOT / "models" / "training_metadata.json"


class PredictionError(Exception):
    pass


def model_ready() -> bool:
    return MODEL_PATH.exists()


def predict_document(text: str) -> dict[str, Any]:
    cleaned = preprocess_text(text)
    if len(cleaned.split()) < 5:
        raise PredictionError("Not enough readable text was found for a reliable prediction.")
    if not model_ready():
        raise PredictionError("The trained model is unavailable. Train the model first.")

    try:
        pipeline = joblib.load(MODEL_PATH)
        probabilities = pipeline.predict_proba([cleaned])[0]
        class_names = pipeline.classes_.tolist()
        predicted_category = pipeline.predict([cleaned])[0]
        probability_map = {
            str(category): float(probability)
            for category, probability in zip(class_names, probabilities)
        }
        confidence = probability_map.get(str(predicted_category), 0.0)
        return {
            "predicted_category": str(predicted_category).replace("_", " ").title(),
            "confidence": confidence,
            "class_probabilities": probability_map,
        }
    except Exception as exc:
        raise PredictionError("The saved model could not be used for prediction.") from exc
