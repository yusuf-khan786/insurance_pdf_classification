from pathlib import Path

import pymupdf


class PDFExtractionError(Exception):
    """Raised when a PDF cannot be extracted safely."""


def extract_text_from_pdf(file_path: str | Path) -> str:
    """Extract text from a PDF and provide clear errors for unsupported PDFs."""
    path = Path(file_path)
    if not path.exists():
        raise PDFExtractionError("PDF file does not exist.")
    if path.suffix.lower() != ".pdf":
        raise PDFExtractionError("Only PDF files are supported.")

    try:
        with pymupdf.open(path) as document:
            if document.needs_pass:
                raise PDFExtractionError("The PDF is password-protected.")

            page_text = [page.get_text("text") for page in document]
            text = "\n".join(page_text).strip()

            if not text:
                raise PDFExtractionError(
                    "No readable text was found. The PDF may be scanned and require OCR."
                )
            return text
    except PDFExtractionError:
        raise
    except (pymupdf.FileDataError, pymupdf.EmptyFileError, RuntimeError, ValueError) as exc:
        raise PDFExtractionError("The PDF is corrupted or could not be read.") from exc
    except Exception as exc:
        raise PDFExtractionError("An unexpected PDF extraction error occurred.") from exc
