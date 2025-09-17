from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from .reader import ReadConfig, read_pdf_text, read_pdf_structured, read_pdf_final_content


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf2rag", description="Extract text from PDF for RAG."
    )
    parser.add_argument("path", help="Path to PDF file")
    parser.add_argument(
        "--max-pages", type=int, default=None, help="Limit number of pages to read"
    )
    parser.add_argument(
        "--no-strip", action="store_true", help="Do not strip line whitespace"
    )
    parser.add_argument(
        "--join-with", default="\n\n", help="Separator used to join pages"
    )
    parser.add_argument(
        "--structured", action="store_true", 
        help="Output structured format with semantic/metadata separation"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output as JSON (only with --structured)"
    )
    parser.add_argument(
        "--semantic-only", action="store_true",
        help="Output only semantic content (only with --structured)"
    )
    parser.add_argument(
        "--final-content", action="store_true",
        help="Output with finalContent field and trace array (semantic content merged)"
    )
    parser.add_argument(
        "--no-separation", action="store_true",
        help="Disable semantic/metadata separation (include all content as semantic)"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = ReadConfig(
        max_pages=args.max_pages,
        strip_whitespace=not args.no_strip,
        join_with=args.join_with,
        separate_metadata=not args.no_separation,
        conservative_separation=not args.no_separation,
    )
    
    if args.final_content:
        # Final content format with trace and data
        result = read_pdf_final_content(Path(args.path), cfg)
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    elif args.structured:
        chunks = read_pdf_structured(Path(args.path), cfg)
        
        if args.semantic_only:
            chunks = [chunk for chunk in chunks if chunk.metadata.get("type") == "semantic"]
        
        if args.json:
            # Output as JSON
            output_data = []
            for chunk in chunks:
                output_data.append({
                    "content": chunk.content,
                    "metadata": chunk.metadata
                })
            json.dump(output_data, sys.stdout, indent=2, ensure_ascii=False)
        else:
            # Output as formatted text
            for chunk in chunks:
                chunk_type = chunk.metadata.get("type", "unknown")
                page = chunk.metadata.get("page", "?")
                print(f"=== {chunk_type.upper()} - Page {page} ===")
                print(chunk.content)
                print()
    else:
        # Original simple text output
        text = read_pdf_text(Path(args.path), cfg)
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")
    
    return 0


if __name__ == "__main__":
    raise SystemExit(main())