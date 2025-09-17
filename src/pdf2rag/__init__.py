from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version("pdf2rag")
except PackageNotFoundError:
    __version__ = "0.1.0"

from .reader import read_pdf_text, read_pdf_structured, read_pdf_final_content, ReadConfig, TextChunk  # noqa: F401
