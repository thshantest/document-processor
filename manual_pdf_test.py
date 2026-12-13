
from pathlib import Path

from app.processors.pdf_processor import extract_text_from_pdf

uploads_dir = Path("uploads")

pdf_files = list(uploads_dir.glob("*.pdf"))

if not pdf_files:
    print("No PDF files found!")
else:
    pdf_path = pdf_files[0]

    text = extract_text_from_pdf(str(pdf_path))

    print("Extracted PDF Text:")
    print("-------------------")
    print(text)
