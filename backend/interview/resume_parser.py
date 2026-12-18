import io

import pymupdf
from docx import Document

from .config import MAX_UPLOAD_BYTES
from .exceptions import InterviewError


ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "text/plain": "txt",
}


def extract_text(filename: str, content_type: str, data: bytes) -> str:
    if not data:
        raise InterviewError("Uploaded document is empty")
    if len(data) > MAX_UPLOAD_BYTES:
        raise InterviewError("Uploaded document exceeds the 10 MB size limit")

    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    document_type = ALLOWED_TYPES.get(content_type)
    if document_type is None:
        document_type = {"pdf": "pdf", "docx": "docx", "txt": "txt"}.get(suffix)
    if document_type is None:
        raise InterviewError("Unsupported file type. Upload PDF, DOCX, or text files only")

    try:
        if document_type == "pdf":
            text = "\n".join(page.get_text() for page in pymupdf.open(stream=data, filetype="pdf"))
        elif document_type == "docx":
            text = "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
        else:
            text = data.decode("utf-8-sig")
    except Exception:
        raise InterviewError("The document could not be read or may be corrupted")

    text = " ".join(text.split())
    if not text:
        raise InterviewError("No readable text was found in the uploaded document")
    return text[:50000]
