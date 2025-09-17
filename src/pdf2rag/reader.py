from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union
import re

from pypdf import PdfReader


@dataclass
class ReadConfig:
    max_pages: Optional[int] = None
    strip_whitespace: bool = True
    join_with: str = "\n\n"
    header_footer_threshold: float = 0.02  # 2% of page height (more conservative)
    separate_metadata: bool = True
    conservative_separation: bool = True  # Use conservative approach to avoid losing content


@dataclass
class TextChunk:
    content: str
    metadata: Dict[str, Union[str, int]]


def _extract_text_with_positions(page) -> List[Tuple[str, float, float]]:
    """Extract text with x,y coordinates for each text element."""
    text_elements = []
    
    def visitor_body(text, cm, tm, fontDict, fontSize):
        # Extract position from transformation matrix
        x = tm[4]  # x translation
        y = tm[5]  # y translation
        text_elements.append((text, x, y))
    
    page.extract_text(visitor_text=visitor_body)
    return text_elements


def _detect_header_footer_regions(text_elements: List[Tuple[str, float, float]], 
                                 page_height: float = 792) -> Tuple[float, float]:
    """Detect header and footer regions based on y-coordinates."""
    if not text_elements:
        return 0.0, page_height
    
    y_coords = [y for _, _, y in text_elements]
    min_y, max_y = min(y_coords), max(y_coords)
    
    # Use a more conservative approach - only consider very top/bottom regions
    # Header region: top 2% of content area (more conservative)
    header_threshold = min_y + (max_y - min_y) * 0.02
    
    # Footer region: bottom 2% of content area (more conservative)
    footer_threshold = max_y - (max_y - min_y) * 0.02
    
    return header_threshold, footer_threshold


def _classify_text_elements(text_elements: List[Tuple[str, float, float]], 
                           header_threshold: float, 
                           footer_threshold: float) -> Tuple[List[str], List[str]]:
    """Classify text elements as semantic content or metadata."""
    semantic_texts = []
    metadata_texts = []
    
    for text, x, y in text_elements:
        # Clean text
        clean_text = text.strip()
        if not clean_text:
            continue
            
        # Check if it's in header/footer regions (very conservative)
        if y <= header_threshold or y >= footer_threshold:
            # Only classify as metadata if it's clearly metadata
            if _is_metadata_text(clean_text):
                metadata_texts.append(clean_text)
            else:
                # If it's in header/footer region but doesn't look like metadata, treat as semantic
                semantic_texts.append(clean_text)
        # Check for common metadata patterns
        elif _is_metadata_text(clean_text):
            metadata_texts.append(clean_text)
        else:
            semantic_texts.append(clean_text)
    
    return semantic_texts, metadata_texts


def _is_metadata_text(text: str) -> bool:
    """Check if text is likely metadata (page numbers, running titles, etc.)."""
    # Page number patterns
    if re.match(r'^\s*\d+\s*$', text):  # Just numbers
        return True
    if re.match(r'^\s*Page\s+\d+\s+of\s+\d+\s*$', text, re.IGNORECASE):
        return True
    if re.match(r'^\s*\d+\s*/\s*\d+\s*$', text):  # Page X/Y format
        return True
    
    # Very short text that's all uppercase (likely headers/footers)
    if len(text) < 30 and text.isupper() and len(text.strip()) > 0:
        return True
        
    # Watermark patterns
    if any(word in text.lower() for word in ['confidential', 'draft', 'watermark']):
        return True
    
    # Table of contents patterns (lots of dots)
    if text.count('.') > len(text) * 0.3 and len(text) < 100:
        return True
        
    return False


def _iter_pages_structured(reader: PdfReader, max_pages: Optional[int], 
                          source_path: str) -> Iterable[TextChunk]:
    """Extract pages with structured content/metadata separation."""
    page_count = 0
    for page in reader.pages:
        if max_pages is not None and page_count >= max_pages:
            break
            
        # Extract text with positions
        text_elements = _extract_text_with_positions(page)
        
        if not text_elements:
            page_count += 1
            continue
            
        # Detect header/footer regions
        header_threshold, footer_threshold = _detect_header_footer_regions(text_elements)
        
        # Classify text elements
        semantic_texts, metadata_texts = _classify_text_elements(
            text_elements, header_threshold, footer_threshold
        )
        
        # Create semantic content chunk
        if semantic_texts:
            content = "\n".join(semantic_texts)
            metadata = {
                "page": page_count + 1,
                "source": source_path,
                "type": "semantic"
            }
            yield TextChunk(content=content, metadata=metadata)
        
        # Create metadata chunk
        if metadata_texts:
            content = "\n".join(metadata_texts)
            metadata = {
                "page": page_count + 1,
                "source": source_path,
                "type": "metadata"
            }
            yield TextChunk(content=content, metadata=metadata)
            
        page_count += 1


def _iter_pages(reader: PdfReader, max_pages: Optional[int]) -> Iterable[str]:
    """Original simple text extraction."""
    page_count = 0
    for page in reader.pages:
        if max_pages is not None and page_count >= max_pages:
            break
        text = page.extract_text() or ""
        yield text
        page_count += 1


def read_pdf_text(path: str | Path, config: Optional[ReadConfig] = None) -> str:
    """Original simple text extraction function."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")
    cfg = config or ReadConfig()
    reader = PdfReader(str(path))
    texts: List[str] = []
    for raw in _iter_pages(reader, cfg.max_pages):
        processed_text = raw
        if cfg.strip_whitespace:
            processed_text = "\n".join(line.strip() for line in processed_text.splitlines())
        texts.append(processed_text)
    return cfg.join_with.join(texts)


def read_pdf_structured(path: str | Path, config: Optional[ReadConfig] = None) -> List[TextChunk]:
    """Extract PDF text with semantic/metadata separation."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")
    cfg = config or ReadConfig()
    reader = PdfReader(str(path))
    
    chunks = []
    for chunk in _iter_pages_structured(reader, cfg.max_pages, str(path)):
        if cfg.strip_whitespace and chunk.content:
            chunk.content = "\n".join(line.strip() for line in chunk.content.splitlines())
        chunks.append(chunk)
    
    return chunks


def read_pdf_final_content(path: str | Path, config: Optional[ReadConfig] = None) -> Dict[str, Union[str, List[Dict]]]:
    """Extract PDF text with finalContent field and trace array."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")
    cfg = config or ReadConfig()
    reader = PdfReader(str(path))
    
    if not cfg.separate_metadata:
        # No separation - treat all content as semantic
        chunks = []
        page_count = 0
        for page in reader.pages:
            if cfg.max_pages is not None and page_count >= cfg.max_pages:
                break
            text = page.extract_text() or ""
            if cfg.strip_whitespace:
                text = "\n".join(line.strip() for line in text.splitlines())
            
            chunk = TextChunk(
                content=text,
                metadata={
                    "page": page_count + 1,
                    "source": str(path),
                    "type": "semantic"
                }
            )
            chunks.append(chunk)
            page_count += 1
        
        # Combine all content
        final_content = cfg.join_with.join([chunk.content for chunk in chunks if chunk.content])
        
        # Create trace array
        trace = []
        for chunk in chunks:
            trace.append({
                "content": chunk.content,
                "metadata": chunk.metadata
            })
        
        return {
            "trace": trace,
            "data": final_content
        }
    
    # Original separation logic
    chunks = []
    for chunk in _iter_pages_structured(reader, cfg.max_pages, str(path)):
        if cfg.strip_whitespace and chunk.content:
            chunk.content = "\n".join(line.strip() for line in chunk.content.splitlines())
        chunks.append(chunk)
    
    # Filter only semantic chunks for final content
    semantic_chunks = [chunk for chunk in chunks if chunk.metadata.get("type") == "semantic"]
    
    # Combine all semantic content
    final_content = cfg.join_with.join([chunk.content for chunk in semantic_chunks if chunk.content])
    
    # If conservative separation is enabled and we're losing too much content, 
    # include some metadata chunks that look like content
    if cfg.conservative_separation and len(final_content) < len(cfg.join_with.join([chunk.content for chunk in chunks if chunk.content])) * 0.85:
        # Include metadata chunks that are long enough to be content
        additional_chunks = []
        for chunk in chunks:
            if (chunk.metadata.get("type") == "metadata" and 
                len(chunk.content) > 100 and  # Long enough to be content
                not _is_metadata_text(chunk.content)):  # Doesn't look like metadata
                additional_chunks.append(chunk)
        
        if additional_chunks:
            additional_content = cfg.join_with.join([chunk.content for chunk in additional_chunks])
            final_content += cfg.join_with + additional_content
    
    # Create trace array with all chunks
    trace = []
    for chunk in chunks:
        trace.append({
            "content": chunk.content,
            "metadata": chunk.metadata
        })
    
    return {
        "trace": trace,
        "data": final_content
    }