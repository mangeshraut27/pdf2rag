# pdf2rag

Lightweight PDF text extractor optimized for Retrieval-Augmented Generation (RAG) pipelines.

## Install

```bash
pip install pdf2rag
```

## Usage

Python API:
```python
from pdf2rag import read_pdf_text, __version__
text = read_pdf_text("sample.pdf")
```

CLI:
```bash
pdf2rag sample.pdf --max-pages 2
```

## Why this library?
- Minimal dependencies (uses pypdf)
- Configurable page limits and joining
- Safe defaults for RAG preprocessing

## Roadmap
- Layout-aware extraction for tables and columns
- Heuristics for headers/footers removal
- Page-level metadata and chunking strategies
