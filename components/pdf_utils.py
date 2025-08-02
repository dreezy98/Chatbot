# components/pdf_utils.py
from PyPDF2 import PdfReader
import io

def extract_pdf_text(file_like_object):
    reader = PdfReader(io.BytesIO(file_like_object))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text
