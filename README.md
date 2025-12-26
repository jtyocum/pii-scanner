# PII Scanner

Offline PII type detector that identifies personally-identifiable information in files using MarkItDown and Microsoft Presidio.

## Summary

`pii_scan.py` processes a list of file paths, extracts text content from each file (PDF, DOCX, images, etc.), and scans for common PII types such as email addresses, phone numbers, Social Security numbers, credit card numbers, and more. All processing is performed locally—no data is sent to external services.

## Usage

```bash
uv run pii_scan.py <list_file>
```

Where `list_file` is a text file containing a newline-separated list of file paths to scan.

### Example

Create a file named `files_to_scan.txt`:

```text
./documents/report.pdf
./data/resume.docx
./archive/invoice.pdf
```

Run the scanner:

```bash
uv run pii_scan.py files_to_scan.txt
```

### Output Format

For each input file, the script prints a line to stdout in one of two formats:

* **File found and scanned:**

  ```text
  /full/path/to/file.pdf: ["EMAIL_ADDRESS", "PHONE_NUMBER"]
  ```

* **File not found:**

  ```text
  /full/path/to/missing.pdf: NOTFOUND
  ```

## Dependencies

The script requires the following Python packages:

* `markitdown` – text extraction from various document formats
* `presidio-analyzer` – PII detection and recognition

Install via uv:

```bash
uv sync
```

Presidio uses spaCy models for NLP. They'll be installed automatically during the first run.

## Notes

* A single `AnalyzerEngine` instance is created and reused across all files for efficiency.
* Files without extractable text (e.g., scanned PDFs without OCR, image-only files) will produce an empty PII array.
* The script exits with status `1` if the list file cannot be read or if a critical error occurs during processing.
