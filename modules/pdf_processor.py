import os
import hashlib
from pathlib import Path

import pymupdf  # PyMuPDF


MAX_FILE_SIZE_MB = 25


class PDFProcessingError(Exception):
    """Raised when a PDF cannot be processed safely."""
    pass


def calculate_file_hash(file_path):
    """Calculate SHA-256 hash to identify duplicate files."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def validate_pdf(file_path):
    """Validate the uploaded PDF before processing."""

    path = Path(file_path)

    if not path.exists():
        raise PDFProcessingError("PDF file does not exist.")

    if not path.is_file():
        raise PDFProcessingError("Provided path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise PDFProcessingError("Only PDF files are supported.")

    file_size_mb = path.stat().st_size / (1024 * 1024)

    if file_size_mb > MAX_FILE_SIZE_MB:
        raise PDFProcessingError(
            f"PDF exceeds the {MAX_FILE_SIZE_MB} MB limit."
        )

    if file_size_mb == 0:
        raise PDFProcessingError("PDF file is empty.")

    return True


def extract_pdf(file_path):
    """
    Extract document metadata and page-wise text.

    Returns a structured Python dictionary.
    """

    validate_pdf(file_path)

    document = None

    try:
        document = pymupdf.open(file_path)

        if not document.is_pdf:
            raise PDFProcessingError("Invalid PDF document.")

        if document.needs_pass:
            raise PDFProcessingError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count == 0:
            raise PDFProcessingError("PDF contains no pages.")

        pages = []
        total_characters = 0
        empty_pages = []
        extracted_pages = 0

        for page_index in range(document.page_count):

            page = document.load_page(page_index)

            # Extract text while preserving line structure.
            page_text = page.get_text("text").strip()

            page_number = page_index + 1

            total_characters += len(page_text)

            if page_text:
                extracted_pages += 1
            else:
                empty_pages.append(page_number)

            pages.append({
                "page_number": page_number,
                "text": page_text,
                "character_count": len(page_text),
                "has_text": bool(page_text)
            })

        metadata = document.metadata or {}

        file_path = str(Path(file_path).resolve())

        result = {
            "success": True,

            "document": {
                "filename": Path(file_path).name,
                "file_path": file_path,
                "file_hash": calculate_file_hash(file_path),
                "file_size_mb": round(
                    os.path.getsize(file_path) / (1024 * 1024), 3
                ),
                "total_pages": document.page_count
            },

            "metadata": {
                "title": metadata.get("title") or "",
                "author": metadata.get("author") or "",
                "subject": metadata.get("subject") or "",
                "creator": metadata.get("creator") or "",
                "creation_date": metadata.get("creationDate") or ""
            },

            "statistics": {
                "total_characters": total_characters,
                "pages_with_text": extracted_pages,
                "empty_pages": empty_pages,
                "extraction_coverage": round(
                    extracted_pages / document.page_count * 100, 2
                )
            },

            "pages": pages,

            "status": (
                "success"
                if extracted_pages == document.page_count
                else "partial"
                if extracted_pages > 0
                else "no_text_detected"
            )
        }

        return result

    except PDFProcessingError:
        raise

    except Exception as error:
        raise PDFProcessingError(
            f"Unable to process PDF: {error}"
        ) from error

    finally:
        if document is not None:
            document.close()