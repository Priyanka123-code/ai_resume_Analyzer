"""PDF text extraction with clear validation errors."""

from io import BytesIO

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

from src.utils.exceptions import PdfExtractionError


class PdfService:
    """Extract selectable text from uploaded resume PDFs."""

    @staticmethod
    def extract_text(pdf_bytes: bytes) -> str:
        if not pdf_bytes:
            raise PdfExtractionError("Please upload a non-empty PDF file.")
        try:
            reader = PdfReader(BytesIO(pdf_bytes))
            if reader.is_encrypted:
                raise PdfExtractionError("Password-protected PDFs are not supported.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except PdfReadError as exc:
            raise PdfExtractionError("The uploaded file is not a readable PDF.") from exc
        except PdfExtractionError:
            raise
        except Exception as exc:
            raise PdfExtractionError("The PDF could not be processed.") from exc
        if len(text) < 30:
            raise PdfExtractionError(
                "No useful text was found. Please upload a text-based PDF, not a scanned image."
            )
        return text
