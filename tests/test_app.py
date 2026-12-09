from unittest.mock import patch

import pandas as pd
import pymupdf
from fastapi.testclient import TestClient

import main
from src import train_model


client = TestClient(main.app)


def make_pdf(text: str = "") -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_homepage_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "PDF DOCUMENT CLASSIFICATION SYSTEM" in response.text


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["application"] == "ready"


def test_invalid_file_upload():
    response = client.post(
        "/predict",
        files={"file": ("document.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400


def test_empty_pdf_upload():
    pdf_bytes = make_pdf()
    response = client.post(
        "/predict",
        files={"file": ("empty.pdf", pdf_bytes, "application/pdf")},
    )
    assert response.status_code in (422, 503)


def test_corrupted_pdf_upload():
    response = client.post(
        "/predict",
        files={"file": ("corrupted.pdf", b"%PDF-1.7 corrupted", "application/pdf")},
    )
    assert response.status_code == 422


def test_model_unavailable():
    pdf_bytes = make_pdf("health insurance policy coverage claim premium")
    with patch("main.model_ready", return_value=False), patch(
        "main.predict_document",
        side_effect=main.PredictionError("The trained model is unavailable."),
    ):
        response = client.post(
            "/predict",
            files={"file": ("policy.pdf", pdf_bytes, "application/pdf")},
        )
    assert response.status_code == 503


def test_valid_prediction_response_format():
    pdf_bytes = make_pdf("health insurance policy coverage claim premium")
    prediction = {
        "predicted_category": "Health Insurance",
        "confidence": 0.91,
        "class_probabilities": {
            "health_insurance": 0.91,
            "loan_agreement": 0.05,
            "vehicle_insurance": 0.04,
        },
    }
    with patch("main.model_ready", return_value=True), patch(
        "main.predict_document",
        return_value=prediction,
    ):
        response = client.post(
            "/predict",
            files={"file": ("policy.pdf", pdf_bytes, "application/pdf")},
        )
    assert response.status_code == 200
    assert response.json() == prediction


def test_training_accepts_balanced_three_category_data(tmp_path, monkeypatch):
    rows = []
    category_examples = {
        "health_insurance": ["health policy claim premium coverage"] * 5,
        "loan_agreement": ["loan borrower interest repayment contract"] * 5,
        "vehicle_insurance": ["vehicle automobile collision repair policy"] * 5,
    }
    for category, examples in category_examples.items():
        rows.extend(
            {"category": category, "extracted_text": f"{text} document {index}"}
            for index, text in enumerate(examples)
        )

    dataset_path = tmp_path / "dataset.csv"
    pd.DataFrame(rows).to_csv(dataset_path, index=False)
    monkeypatch.setattr(train_model, "DATASET_PATH", dataset_path)
    monkeypatch.setattr(train_model, "MODEL_PATH", tmp_path / "model.joblib")
    monkeypatch.setattr(train_model, "METADATA_PATH", tmp_path / "metadata.json")

    metadata = train_model.train_model()

    assert metadata["dataset_size"] == 15
    assert metadata["training_size"] == 12
    assert metadata["testing_size"] == 3
