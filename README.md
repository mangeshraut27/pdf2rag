# pdf2rag

Lightweight PDF text extractor optimized for Retrieval-Augmented Generation (RAG) pipelines with intelligent semantic/metadata separation.

## Install

```bash
pip install pdf2rag
```

## Usage

### Python API

Simple text extraction:
```python
from pdf2rag import read_pdf_text, __version__
text = read_pdf_text("sample.pdf")
```

Structured extraction with semantic/metadata separation:
```python
from pdf2rag import read_pdf_structured, ReadConfig, TextChunk

# Extract with content/metadata separation
chunks = read_pdf_structured("sample.pdf", ReadConfig(max_pages=5))

for chunk in chunks:
    print(f"Type: {chunk.metadata['type']}")
    print(f"Page: {chunk.metadata['page']}")
    print(f"Content: {chunk.content[:100]}...")
```

### CLI

Simple text extraction:
```bash
pdf2rag sample.pdf --max-pages 2
```

Structured output with semantic/metadata separation:
```bash
# Formatted output
pdf2rag sample.pdf --structured --max-pages 2

# JSON output
pdf2rag sample.pdf --structured --json --max-pages 2

# Only semantic content (no headers/footers)
pdf2rag sample.pdf --structured --semantic-only --max-pages 2
```

## Features

- **Semantic/Metadata Separation**: Automatically detects and separates main content from headers, footers, page numbers, and other metadata
- **Header/Footer Detection**: Uses y-coordinate analysis to identify header/footer regions (top/bottom 5% of page)
- **Pattern Recognition**: Identifies common metadata patterns (page numbers, running titles, watermarks)
- **Structured Output**: Returns chunks with content and metadata for each page
- **Minimal Dependencies**: Uses only pypdf for PDF processing
- **RAG-Optimized**: Clean semantic content perfect for vector embeddings

## Output Format

Each chunk contains:
```json
{
  "content": "This is the actual paragraph text...",
  "metadata": {
    "page": 12,
    "source": "report.pdf",
    "type": "semantic"  // or "metadata"
  }
}
```

## Why this library?
- **Intelligent Separation**: Automatically separates meaningful content from page metadata
- **RAG-Ready**: Clean semantic content perfect for vector databases
- **Configurable**: Adjustable header/footer detection thresholds
- **Multiple Output Formats**: Plain text, structured text, or JSON
- **Minimal Dependencies**: Lightweight with just pypdf
