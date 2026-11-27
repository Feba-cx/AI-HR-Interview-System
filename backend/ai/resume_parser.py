import fitz


def extract_resume_text(pdf_path):
    """
    Extracts all text from a PDF resume.
    """

    text = ""

    document = fitz.open(pdf_path)

    for page in document:
        text += page.get_text()

    document.close()

    return text