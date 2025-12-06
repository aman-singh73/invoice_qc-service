"""
Debug script to see what text is extracted from PDFs
"""
import pdfplumber
from pathlib import Path

def debug_pdf(pdf_path):
    """Extract and print text from a PDF to see its structure."""
    print(f"\n{'='*60}")
    print(f"Debugging: {pdf_path.name}")
    print('='*60)
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            print(f"\n--- Page {i} ---")
            print(text)
            print("\n")

# Debug first 2 PDFs
pdf_dir = Path('pdfs')
pdf_files = list(pdf_dir.glob('*.pdf'))[:2]  # Only first 2 to avoid too much output

for pdf_file in pdf_files:
    debug_pdf(pdf_file)