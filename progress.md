# Project Progress: LLC Document Management

## Summary
The goal of this project is to create professional, print-ready business documents (contracts, NDAs, etc.) using a Markdown-as-source workflow on a headless server.

---

## Status: March 8, 2026

### 1. **Infrastructure & Environment**
- [x] **Pandoc Installed:** Used for converting Markdown to `.docx` (Microsoft Word) for redlining and legal review.
- [x] **Python Virtual Environment:** Created in `/venv` to manage dependencies cleanly.
- [x] **WeasyPrint Integrated:** Installed in the venv for high-quality HTML-to-PDF conversion.

### 2. **Professional Styling**
- [x] **`business_style.css` Created:** Standardized styling for business documents.
    - 1-inch margins
    - Times New Roman font (standard for legal work)
    - Justified text
    - Signature block layout

### 3. **Templates & Automation**
- [x] **`nda_template.md` Drafted:** A clean, Mutual Non-Disclosure Agreement with placeholders.
- [x] **`make_contract.py` Developed:**
    - Performs variable replacement (`{{CLIENT_NAME}}`, etc.)
    - Generates both a professional HTML file and a print-ready PDF.
    - Tied directly to the local virtual environment for reliability.

---

## Document Workflow: Markdown to Word (DOCX)
While Markdown is the source of truth, **DOCX** is the standard for legal negotiations (redlining).

### 1. **Export for Review**
To send a contract to a client for redlining, convert the Markdown to a Word doc:
```bash
pandoc nda_template.md -o nda_for_review.docx
```

### 2. **The "Redline" Loop**
- **Export:** Send the `.docx` to the client. They make edits using "Track Changes."
- **Import:** When they send it back, convert their edits back to Markdown to see exactly what changed:
  ```bash
  pandoc client_edits.docx -t markdown -o client_edits.md
  ```
- **Sync:** Compare the files (e.g., `diff nda_template.md client_edits.md`) and update your master template.

### 3. **Benefits**
- **Version Control:** Use `git` to track legal changes over time.
- **Formatting Consistency:** Even if the client messes up the Word formatting, your `make_contract.py` script will always produce a clean, professional PDF based on your `business_style.css`.

### 4. **Printing & Hardware**
- [x] **CUPS Installed:** Base printing system is ready.
- [x] **Signature Integrated:** Digital signature added to templates.
- [ ] **Printer Connection:** Currently troubleshooting physical USB connection (not yet seen by `lsusb`).

---

## Roadmap: Trademark Protection for "Ayrio"

### 1. **Current Status: Postponed**
- [ ] **USPTO Filing:** Application not yet submitted. (Estimated cost: $250 for TEAS Plus).
- [x] **"Use in Commerce" Established:** Website at `ayrio.net` is live and offering services.

### 2. **Proposed Filing Strategy**
- **Mark Type:** Standard Character Mark (Word Mark) for "**ayrio**".
- **Filing Basis:** Section 1(a) - Use in Commerce.
- **Primary Class 42 (Technology Services):**
    - *Scope:* Technology consultation in the field of artificial intelligence; Information technology (IT) consulting services; Design and development of computer software for institutional automation.
- **Secondary Class 35 (Business Services):**
    - *Scope:* Business management consulting and advisory services, namely, providing business process automation for non-profit organizations.

### 3. **Preparation Checklist (Ready for Launch)**
- [x] **Specimen Identified:** Screenshots of `ayrio.net` showing the brand and "Get Started" CTA.
- [x] **Owner Identified:** Ayrio LLC (Wyoming).
- [ ] **Date of First Use:** Determine the exact date the website went live or the first invoice was sent.

---

## Next Steps
- [x] **Open Business Bank Account:** Account opened with Relay Financial.
- [x] **Obtain EIN from IRS:** EIN obtained for Ayrio LLC (owned by Trust).
- [ ] Draft an **Engagement Letter** template.
- [ ] Draft a **Customer Service Agreement** template.
- [ ] Create a "Build All" script for bulk document generation.
- [ ] Integrate Git for version-controlling contract revisions.
