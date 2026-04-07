from PyPDF2 import PdfReader

def extract_text(file_path):
    # Handle TXT files
    if file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    # Handle PDF files
    elif file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    else:
        raise Exception("Unsupported file format. Only PDF and TXT allowed.")