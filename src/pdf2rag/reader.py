from dataclasses import dataclass
        from pathlib import Path
        from typing import Iterable, List, Optional

        from pypdf import PdfReader


        @dataclass
        class ReadConfig:
            max_pages: Optional[int] = None
            strip_whitespace: bool = True
            join_with: str = "

"


        def _iter_pages(reader: PdfReader, max_pages: Optional[int]) -> Iterable[str]:
            page_count = 0
            for page in reader.pages:
                if max_pages is not None and page_count >= max_pages:
                    break
                text = page.extract_text() or ""
                yield text
                page_count += 1


        def read_pdf_text(path: str | Path, config: Optional[ReadConfig] = None) -> str:
            path = Path(path)
            if not path.exists():
                raise FileNotFoundError(f"PDF not found: {path}")
            cfg = config or ReadConfig()
            reader = PdfReader(str(path))
            texts: List[str] = []
            for raw in _iter_pages(reader, cfg.max_pages):
                processed_text = raw
                if cfg.strip_whitespace:
                    processed_text = "
".join(line.strip() for line in processed_text.splitlines())
                texts.append(processed_text)
            return cfg.join_with.join(texts)
