#!/usr/bin/env python3
"""
pii_scan.py - Offline PII type detector using MarkItDown + Presidio.

Usage:
    python pii_scan.py <list_file>

Where:
    list_file is a text file containing a newline-separated list of file
    paths to scan for PII.

Output:
    For each input file, prints a line to stdout in one of two formats:
        <full_file_path>: <JSON array of PII types>
    Example:
        /home/user/doc.pdf: ["EMAIL_ADDRESS", "PHONE_NUMBER"]

    For files that cannot be found:
        <full_file_path>: NOTFOUND

Notes:
    - A single Presidio AnalyzerEngine is instantiated once and reused for
      all files to improve performance.
    - For image-only files or scanned PDFs without OCR, no text will be
      extracted, resulting in an empty PII array.
"""

import argparse
import json
import sys
from pathlib import Path
from markitdown import MarkItDown
from presidio_analyzer import AnalyzerEngine

def extract_text(file_path: Path) -> str:
    """Extract text from the file using MarkItDown.

    Args:
        file_path: Path object pointing to the file to be processed.

    Returns:
        A string containing the extracted text (or Markdown) content.
        Returns an empty string if no text content could be extracted.

    Summary:
        Initializes a MarkItDown instance and calls convert() on the file.
        Attempts to obtain plain text via the text_content attribute,
        falls back to the markdown attribute, and finally coerces the
        result to string if necessary. Exits with status 1 on any error.
    """
    try:
        md = MarkItDown()
        result = md.convert(str(file_path))
        # markitdown returns a conversion result; try to prefer plain text.
        text = getattr(result, "text_content", None) or getattr(result, "markdown", None) or ""
        if not text and result:
            # As a last resort, coerce to string
            text = str(result)
        return text
    except Exception as e:
        print(f"Exception (extract_text): {e}" );
        sys.exit(1)


def analyze_text(text: str, analyzer: AnalyzerEngine) -> list:
    """Analyze text with Presidio using a local spaCy model.

    Args:
        text: The text content to be scanned for PII.
        analyzer: A Presidio AnalyzerEngine instance used to perform analysis.

    Returns:
        A sorted list of unique PII entity type strings found in the text
        (e.g., ["EMAIL_ADDRESS", "PHONE_NUMBER"]).

    Summary:
        Calls the AnalyzerEngine's analyze() method with the provided text,
        collects the entity_type from each result, deduplicates them via a
        set, sorts alphabetically, and returns the list. Exits with status 1
        on any error.
    """
    try:
        results = analyzer.analyze(text=text, language="en")
        pii_types = sorted({r.entity_type for r in results})
        return pii_types
    except Exception as e:
        print(f"Exception (analyze_text): {e}");
        sys.exit(1)


def main():
    """Process a list of files and detect PII types in each.

    Args:
        None. Parses a single required command-line argument: list_file,
        which is the path to a text file containing newline-separated file
        paths to scan.

    Returns:
        None. Prints results to stdout in the format:
            <full_file_path>: <JSON array of PII types>
        For files that cannot be found:
            <full_file_path>: NOTFOUND

    Summary:
        - Validates that the provided list file exists.
        - Reads each line as a file path, skipping empty lines.
        - For each file:
            * If not found, prints NOTFOUND with the resolved path.
            * If found, extracts text with extract_text(), analyzes it with
              analyze_text() using a shared AnalyzerEngine, and prints the
              resolved path followed by a JSON array of detected PII types.
        - Exits with status 1 if the list file cannot be read.
    """
    parser = argparse.ArgumentParser(
        description="Process a list of files and detect PII types in each (offline) using markitdown + Presidio."
    )
    parser.add_argument("list_file", help="Path to a file containing a newline‑separated list of file paths to scan")
    args = parser.parse_args()

    try:
        list_path = Path(args.list_file)
        if not list_path.is_file():
            raise FileNotFoundError(f"{list_path} does not exist")
    except Exception as e:
        print(f"Exception: {e}");
        sys.exit(1)

    # Load the list of file paths (one per line)
    try:
        file_lines = list_path.read_text().splitlines()
    except Exception as e:
        print(f"Exception reading list file: {e}");
        sys.exit(1)

    analyzer = AnalyzerEngine()

    for line in file_lines:
        line = line.strip()
        if not line:
            continue  # skip empty lines
        file_path = Path(line)
        if not file_path.is_file():
            # Output not‑found error with full resolved path
            print(f"{file_path.resolve()}: NOTFOUND")
            continue
        # Extract and analyze
        pii_types = analyze_text(extract_text(file_path), analyzer)
        # Output path and JSON array of PII types
        print(f"{file_path.resolve()}: {json.dumps(pii_types, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
