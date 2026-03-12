#!/home/ryan/md/llc/venv/bin/python3
import sys
import os
import markdown
from weasyprint import HTML

def convert_md_to_pdf(md_file_path, css_path="business_style.css"):
    if not os.path.exists(md_file_path):
        print(f"Error: {md_file_path} not found.")
        return

    # Read the markdown file
    with open(md_file_path, 'r') as f:
        content = f.read()

    # Convert Markdown to HTML
    html_body = markdown.markdown(content, extensions=['extra', 'nl2br'])

    # Get absolute path for CSS and base directory for images
    abs_css_path = os.path.abspath(css_path)
    base_dir = os.path.dirname(os.path.abspath(md_file_path))

    # Wrap in HTML structure
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <link rel="stylesheet" href="file://{abs_css_path}">
    <style>
        .signature-block {{ page-break-inside: avoid; }}
        .signature-image {{ 
            display: block;
            max-width: 200px;
            max-height: 80px;
            margin-bottom: -15px;
        }}
    </style>
</head>
<body>
{html_body}
</body>
</html>
"""

    # Define output filenames
    base_name = os.path.splitext(md_file_path)[0]
    pdf_filename = f"{base_name}.pdf"

    # Generate PDF
    HTML(string=html_content, base_url=base_dir).write_pdf(pdf_filename)
    print(f"Successfully generated: {pdf_filename}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ./md_to_pdf.py <markdown_file>")
        sys.exit(1)
    
    md_file = sys.argv[1]
    convert_md_to_pdf(md_file)
