from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version("pdf2rag")
except PackageNotFoundError:
    __version__ = "0.1.0"

from .reader import read_pdf_text, read_pdf_structured, ReadConfig, TextChunk  # noqa: F401
