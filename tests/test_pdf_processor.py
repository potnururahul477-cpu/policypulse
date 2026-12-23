import pytest
import pymupdf

from modules.pdf_processor import (
    extract_pdf,
    validate_pdf,
    PDFProcessingError
)


def create_sample_pdf(path):

    document =pymupdf.open()

    page1 = document.new_page()
    page1.insert_text(
        (72, 72),
        "University Policy\nAttendance must be 75 percent."
    )

    page2 = document.new_page()
    page2.insert_text(
        (72, 72),
        "Examination Rules\nSubmit applications on time."
    )

    document.save(path)
    document.close()


def test_extract_pdf(tmp_path):

    pdf_path = tmp_path / "sample.pdf"

    create_sample_pdf(pdf_path)

    result = extract_pdf(str(pdf_path))

    assert result["success"] is True
    assert result["document"]["total_pages"] == 2
    assert result["statistics"]["pages_with_text"] == 2
    assert result["status"] == "success"


def test_page_numbers(tmp_path):

    pdf_path = tmp_path / "sample.pdf"

    create_sample_pdf(pdf_path)

    result = extract_pdf(str(pdf_path))

    assert result["pages"][0]["page_number"] == 1
    assert result["pages"][1]["page_number"] == 2


def test_invalid_extension(tmp_path):

    file_path = tmp_path / "test.txt"

    file_path.write_text("Not a PDF")

    with pytest.raises(PDFProcessingError):
        validate_pdf(str(file_path))


def test_missing_file():

    with pytest.raises(PDFProcessingError):
        extract_pdf("missing.pdf")


def test_empty_pdf(tmp_path):
    pdf_path = tmp_path / "empty.pdf"

    # Create a zero-byte PDF file
    pdf_path.write_bytes(b"")

    with pytest.raises(PDFProcessingError, match="empty"):
        extract_pdf(pdf_path)