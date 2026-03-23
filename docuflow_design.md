# DocuFlow Design Document

## 1. Core Concept & Value Proposition
The goal is to build a document management product that brings the power of developer tools (Git, Markdown) to legal, bureaucratic, and business documents. It solves the "version chaos" problem (e.g., `contract_final_v3_REAL_final.pdf`) and bridges the gap between modern text formats and legacy formats (Word, Scanned PDFs).

**Source of Truth:** All documents are fundamentally stored as Markdown in a Git repository. 
**Interoperability Layer:** The system acts as a universal translator, absorbing chaotic formats from external parties, providing multiple review avenues, and translating them back into clean, diffable Markdown.

## 2. Technical Architecture for Key Features

### Feature 1: Markdown & Git Version Control with Attribution
*   **Storage:** A Git repository per workspace or project. Each document is a `.md` file.
*   **True Authorship:** When ingesting a document from a counterparty, DocuFlow will attribute the Git commit directly to them using `git commit --author="Counterparty Name <email@domain.com>"`. This turns the `git log` into a legally sound chain of custody showing exactly who made which edits, alongside your own commits.
*   **Diffing:** Leverage Git's native diffing capabilities to track history, who made changes, and when.

### Feature 2: Offline-First & Auto-Sync Architecture
*   **Decentralized by Default:** Legal professionals often work on airplanes or prefer local laptops over centralized portals like SharePoint. The core DocuFlow engine runs entirely locally, allowing full review, ingestion, and committing while completely disconnected from the internet.
*   **Idiot-Proof Auto-Sync:** Because users forget to push, DocuFlow will implement a background sync mechanism. It will maintain a connection to a central bare Git repository (the "remote"). Whenever a commit is made, it will attempt to push in the background. If the user is offline, the system queues the changes and automatically pushes them the moment internet connectivity is restored, ensuring the central backup is always silently updated.

### Feature 3: Handling "Shitty PDFs" (OCR & Cleanup)
*   **Ingestion Pipeline:**
    1.  **Detection:** Identify if the PDF contains a text layer or is purely an image (scan).
    2.  **OCR:** If scanned, run through an OCR engine (e.g., Tesseract).
    3.  **LLM Cleanup:** Pass the raw OCR output through an LLM (like Gemini) to fix artifacts while strictly preserving the original meaning.
    4.  **Diff Generation:** Compare the cleaned Markdown against the last known Git baseline.

### Feature 4: Word Docs & Track Changes (Ingestion & Export)
*   **Ingestion & Review Options:**
    *   **External Editor Flow:** Eject the document into `.docx`, open it in Microsoft Word, accept/reject track changes natively, save, and have DocuFlow ingest the resolved state.
    *   **Native CLI/Web Diff Review:** A built-in GitHub PR-style interface. The user can accept/reject chunks of Markdown directly without leaving the tool.
*   **Export with Track Changes:** The tool takes the Markdown diff against the last sent version and generates a `.docx` file with those changes explicitly marked as Track Changes (`<w:ins>` and `<w:del>`).

### Feature 5: Google Drive & Cloud Integration Options
To handle documents shared via Google Drive without forcing users into a centralized portal, DocuFlow will offer:
*   **Option A (Direct Link Ingestion):** The user runs `docuflow ingest [Google Drive URL]`. The CLI authenticates, downloads the file directly to the local workspace, and begins the standard diffing/processing pipeline.
*   **Option B (Background Folder Watcher):** A lightweight background daemon that watches a specific synchronized local folder (e.g., Google Drive Desktop folder). When a new file appears, it automatically drafts a pending DocuFlow review.

### Feature 6: Premium PDF Rendering
*   **"Kick-Ass" CSS Generation:** Use highly curated CSS paired with an HTML-to-PDF engine to render the Markdown.
*   **Corporate Standardization:** Users can define standard CSS themes to ensure every exported PDF matches corporate branding exactly.

## 3. Tech Stack & Dependencies

### Python Libraries
- `python-docx`: DOCX manipulation.
- `pytesseract`: OCR interface.
- `pdf2image`: PDF to image conversion (needs `poppler`).
- `weasyprint`: HTML to PDF rendering.
- `markdown`: Markdown to HTML.
- `click`: CLI framework.
- `GitPython`: Git interaction.
- `google-generativeai`: Gemini LLM API.
- `pypandoc`: Universal document converter (needs `pandoc`).

### System Dependencies
- `tesseract-ocr`: For OCR on scanned PDFs.
- `poppler-utils`: For `pdf2image`.
- `pandoc`: For robust document conversions.
- `libpangocairo-1.0-0` (and related): For `weasyprint` rendering.

## 5. Distribution & Portability

To ensure DocuFlow is useful for non-technical users on Windows and macOS who may not have `git`, `tesseract`, or `pandoc` installed:

### Distribution Strategy
1.  **Bundled Executable (V1 Prototype):** Use `PyInstaller` to create a single-file executable for each platform. 
2.  **Embedded Binaries:** The installer/executable should bundle minimal, portable versions of:
    *   **Git:** Using a library like `dulwich` (pure Python) or bundling a "portable git" binary.
    *   **Pandoc:** A standalone binary included in the distribution.
    *   **Tesseract:** Pre-compiled binaries for the target OS.
3.  **V2 Golang Port:** Moving to Go will allow for static linking of most dependencies, resulting in a single, fast, zero-dependency binary (excluding OCR engines which are typically large).

### Cross-Platform Resilience
*   **Path Handling:** Use `pathlib` for all file operations to avoid Windows/Unix separator issues.
*   **Dependency Checks:** The CLI will perform a "System Check" on startup, providing direct download links or automated install scripts for any missing components.

## 6. Product Workflow (The "Happy Path")
1.  **Draft:** User writes a contract in clean Markdown on their laptop (online or offline).
2.  **Render & Send:** `docuflow export --to pdf`. Platform generates a branded PDF and sends it.
3.  **Negotiate:** Counterparty returns an edited `.docx`, a scanned PDF, or shares a Google Drive link.
4.  **Ingest & Review:** 
    *   User drags the file into DocuFlow or uses `docuflow ingest [link]`.
    *   The commit is authored under the counterparty's email.
    *   User reviews the GitHub-style diff and accepts/rejects changes.
5.  **Finalize & Auto-Sync:** The user commits the final version. The background daemon automatically pushes to the central remote repository as soon as the user is online.
