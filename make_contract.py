#!/home/ryan/md/llc/venv/bin/python3
import sys
import os
import markdown
from weasyprint import HTML

def generate_contract(template_path, client_name, client_type, term="2", date="March 9, 2026"):
    if not os.path.exists(template_path):
        print(f"Error: Template {template_path} not found.")
        return

    # Read the template
    with open(template_path, 'r') as f:
        content = f.read()

    # Replace placeholders
    # Note: {{PROVIDER_NAME}} is hardcoded as Ayrio LLC
    replacements = {
        "{{CLIENT_NAME}}": client_name,
        "{{CLIENT_ENTITY_TYPE}}": client_type,
        "{{TERM_YEARS}}": term,
        "{{DATE}}": date
    }
    
    for key, value in replacements.items():
        content = content.replace(key, value)

    # Wrap in HTML structure for WeasyPrint
    css_path = os.path.abspath("business_style.css")
    html_body = markdown.markdown(content, extensions=['extra', 'nl2br'])
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <link rel="stylesheet" href="file://{css_path}">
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
    
    # Generate output filenames based on template type
    template_name = os.path.splitext(os.path.basename(template_path))[0]
    safe_client_name = client_name.lower().replace(' ', '_')
    base_output_name = f"{template_name}_{safe_client_name}"
    
    html_filename = f"{base_output_name}.html"
    pdf_filename = f"{base_output_name}.pdf"

    # Save HTML
    with open(html_filename, 'w') as f:
        f.write(html_content)
    print(f"Generated HTML: {html_filename}")

    # Generate PDF
    HTML(string=html_content, base_url=".").write_pdf(pdf_filename)
    print(f"Generated PDF:  {pdf_filename}")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: ./make_contract.py <template_file> <Client Name> <Client Entity Type> [Term/Notes] [Date]")
        print("Example: ./make_contract.py service_agreement_template.md \"Tech Nonprofit\" \"501(c)(3)\"")
        sys.exit(1)
    
    template_file = sys.argv[1]
    client_name = sys.argv[2]
    client_type = sys.argv[3]
    term = sys.argv[4] if len(sys.argv) > 4 else "2"
    date = sys.argv[5] if len(sys.argv) > 5 else "March 9, 2026"
    
    generate_contract(template_file, client_name, client_type, term, date)
