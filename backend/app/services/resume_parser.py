
import re
from pathlib import Path

import pymupdf
from docx import Document


def clean_extracted_text(text: str) -> str:
    """Clean unnecessary whitespace while preserving useful line breaks."""

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(file_path: str) -> str:
    """Extract selectable text from all pages of a PDF resume."""

    extracted_pages = []

    with pymupdf.open(file_path) as pdf:

        if pdf.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text("text")

            if page_text.strip():
                extracted_pages.append(
                    f"\n--- Page {page_number} ---\n{page_text}"
                )

    return clean_extracted_text("\n".join(extracted_pages))


def extract_text_from_docx(file_path: str) -> str:
    """Extract paragraphs, tables, headers and footers from DOCX."""

    document = Document(file_path)

    extracted_content = []

    # Extract document paragraphs
    for paragraph in document.paragraphs:

        paragraph_text = paragraph.text.strip()

        if paragraph_text:
            extracted_content.append(paragraph_text)

    # Extract document tables
    for table in document.tables:

        for row in table.rows:

            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                extracted_content.append(" | ".join(row_text))

    # Extract headers and footers
    for section in document.sections:

        header_text = [
            paragraph.text.strip()
            for paragraph in section.header.paragraphs
            if paragraph.text.strip()
        ]

        footer_text = [
            paragraph.text.strip()
            for paragraph in section.footer.paragraphs
            if paragraph.text.strip()
        ]

        extracted_content.extend(header_text)
        extracted_content.extend(footer_text)

    return clean_extracted_text("\n".join(extracted_content))


def extract_resume_text(file_path: str) -> str:
    """
    Extract text from supported resume formats.

    Supported:
    - PDF
    - DOCX

    Returns extracted text as a string.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Resume file not found.")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(str(path))

    elif extension == ".docx":
        return extract_text_from_docx(str(path))

    else:
        raise ValueError("Unsupported resume format.")
