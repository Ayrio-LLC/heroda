# DocuFlow

DocuFlow is a Git-based document management system that treats Markdown as the source of truth for legal and business documents.

## Installation
```bash
pip install -r requirements.txt
```

## Quick Start
1.  **Initialize workspace:**
    ```bash
    python docuflow.py init .
    ```
2.  **Export to PDF:**
    ```bash
    python docuflow.py export my_contract.md --to pdf
    ```
3.  **Export to DOCX with Track Changes:**
    (Requires at least one commit in git)
    ```bash
    python docuflow.py export my_contract.md --to docx --track-changes
    ```
4.  **Ingest from counterparty:**
    ```bash
    python docuflow.py ingest inbound_contract.pdf --author-name "Jane Doe" --author-email "jane@example.com"
    ```

## Environment Variables
-   `GEMINI_API_KEY`: Required for LLM cleanup during ingestion.
