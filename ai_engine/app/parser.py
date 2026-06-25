import os
import re
import unicodedata

def clean_text(text: str) -> str:
    """
    Cleans extracted text by normalizing whitespace, stripping control characters,
    and repairing common PDF extraction artifacts.
    """
    if not text:
        return ""
    # Normalize unicode characters
    text = unicodedata.normalize("NFKC", text)
    # Replace carriage returns and vertical tabs with standard newlines
    text = text.replace("\r", "\n")
    # Replace multiple spaces with a single space
    text = re.sub(r"[ \t]+", " ", text)
    # Replace three or more consecutive newlines with a double newline to preserve paragraphs
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip leading/trailing whitespace
    return text.strip()

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extracts text from a PDF file using PyPDF or pdfplumber if available,
    falling back to basic text extraction methods if packages are missing.
    """
    text_content = []
    
    # Try pdfplumber first (better formatting and tables)
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        if text_content:
            return "\n".join(text_content)
    except ImportError:
        pass
    
    # Try PyPDF2 / pypdf as a second option
    try:
        import pypdf
        reader = pypdf.PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content.append(page_text)
        if text_content:
            return "\n".join(text_content)
    except ImportError:
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(file_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
            if text_content:
                return "\n".join(text_content)
        except ImportError:
            pass

    # If all libraries fail, raise an informative exception
    raise ImportError(
        "No PDF parser library installed. Please install 'pdfplumber' or 'pypdf'."
    )

def extract_text_from_docx(file_path: str) -> str:
    """
    Extracts text from a DOCX file using python-docx.
    """
    try:
        import docx
        doc = docx.Document(file_path)
        text_content = []
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text_content.append(paragraph.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text]
                if row_text:
                    text_content.append(" | ".join(row_text))
        return "\n".join(text_content)
    except ImportError:
        raise ImportError("python-docx is not installed. Please install 'python-docx'.")

def extract_text_from_txt(file_path: str) -> str:
    """
    Extracts text from a plain text file.
    """
    for encoding in ("utf-8", "latin-1", "utf-16"):
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError(
        f"Could not decode TXT file {file_path} using standard encodings."
    )

def extract_text_from_file(file_path: str) -> str:
    """
    Main entrypoint to extract and clean text from PDF, DOCX, or TXT resumes.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".pdf":
        raw_text = extract_text_from_pdf(file_path)
    elif ext in (".docx", ".doc"):
        raw_text = extract_text_from_docx(file_path)
    elif ext in (".txt", ".md"):
        raw_text = extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
        
    return clean_text(raw_text)

if __name__ == "__main__":
    # Quick sanity check code
    print("Parser module loaded successfully.")
