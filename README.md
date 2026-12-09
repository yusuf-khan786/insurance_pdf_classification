# PDF Document Classification System

A FastAPI and machine-learning project that extracts text from PDFs and predicts:

- Health Insurance
- Loan Agreement
- Vehicle Insurance

## Setup on Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Dataset preparation

Place the documents in these folders:

- `dataset/health_insurance/*.pdf`
- `dataset/loan_agreement/*.pdf`
- `dataset/vehicle_insurance/*.pdf`

The project does not treat synthetic documents as genuine. For an optional,
clearly labeled pipeline demo only, generate synthetic PDFs:

```powershell
python -m src.create_synthetic_demo_pdfs
```

These are not real contracts or insurance policies, and results trained on them
are not meaningful real-world evaluation. For useful evaluation, use real,
appropriately sourced and labeled documents. Build the dataset and train:

```powershell
python -m src.dataset_builder
python -m src.train_model
```

Training requires at least 11 valid documents overall for a stratified 80/20
train/test split across three categories, and at least two documents per
category. More balanced, representative PDFs are recommended for meaningful
evaluation.

## Run the server

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8003
```

Open: http://127.0.0.1:8003

## Test

```powershell
pytest -q
```

Scanned PDFs require OCR; PyMuPDF text extraction cannot read image-only documents.
