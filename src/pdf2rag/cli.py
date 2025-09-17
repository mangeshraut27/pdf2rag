from __future__ import annotations
        import argparse
        from pathlib import Path
        import sys

        from .reader import ReadConfig, read_pdf_text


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
                "--join-with", default="

", help="Separator used to join pages"
            )
            return parser


        def main(argv: list[str] | None = None) -> int:
            parser = build_parser()
            args = parser.parse_args(argv)
            cfg = ReadConfig(
                max_pages=args.max_pages,
                strip_whitespace=not args.no_strip,
                join_with=args.join_with,
            )
            text = read_pdf_text(Path(args.path), cfg)
            sys.stdout.write(text)
            if not text.endswith("
"):
                sys.stdout.write("
")
            return 0


        if __name__ == "__main__":
            raise SystemExit(main())
