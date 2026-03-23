import click
import os
import markdown
from weasyprint import HTML
from git import Repo
from docx import Document
import pypandoc
import pytesseract
from pdf2image import convert_from_path
from cleanup import cleanup_ocr_text
from redline import generate_redline_docx
from dotenv import load_dotenv

load_dotenv()

@click.group()
def cli():
    """DocuFlow: Markdown & Git-based Document Management."""
    pass

import shutil
from pathlib import Path

@cli.command()
def check():
    """Perform a system dependency check."""
    click.echo("DocuFlow System Check:")
    
    dependencies = {
        "git": "https://git-scm.com/downloads",
        "pandoc": "https://pandoc.org/installing.html",
        "tesseract": "https://tesseract-ocr.github.io/tessdoc/Installation.html",
    }
    
    all_found = True
    for cmd, link in dependencies.items():
        if shutil.which(cmd):
            click.secho(f"  [PASS] {cmd} found.", fg="green")
        else:
            click.secho(f"  [FAIL] {cmd} NOT FOUND. Install from: {link}", fg="red")
            all_found = False
            
    if all_found:
        click.secho("\nDocuFlow is ready to use!", fg="blue", bold=True)
    else:
        click.secho("\nWarning: Some features may not work without missing dependencies.", fg="yellow")

@cli.command()
@click.argument('repo_path', default='.')
def init(repo_path):
    """Initialize a new DocuFlow workspace."""
    if not os.path.exists(repo_path):
        os.makedirs(repo_path)
    
    try:
        Repo.init(repo_path)
        click.echo(f"Initialized DocuFlow workspace at {os.path.abspath(repo_path)}")
    except Exception as e:
        click.echo(f"Error initializing git repository: {e}", err=True)

@cli.command()
@click.argument('file_path')
@click.option('--to', type=click.Choice(['pdf', 'docx']), default='pdf', help='Format to export to.')
@click.option('--theme', default='business_style.css', help='CSS theme for PDF export.')
@click.option('--track-changes', is_flag=True, help='Generate redline DOCX from previous commit.')
def export(file_path, to, theme, track_changes):
    """Export a Markdown document to PDF or DOCX."""
    if not os.path.exists(file_path):
        click.echo(f"Error: File {file_path} not found.", err=True)
        return

    output_path = os.path.splitext(file_path)[0] + f".{to}"
    
    with open(file_path, 'r') as f:
        new_md_content = f.read()

    if to == 'pdf':
        click.echo(f"Exporting {file_path} to PDF using theme {theme}...")
        html_content = markdown.markdown(new_md_content, extensions=['extra', 'smarty'])
        # Wrap in standard HTML template for CSS styling
        styled_html = f"""
        <html>
            <head>
                <link rel="stylesheet" href="{theme}">
            </head>
            <body>
                {html_content}
            </body>
        </html>
        """
        HTML(string=styled_html, base_url=".").write_pdf(output_path)
    elif to == 'docx':
        if track_changes:
            click.echo(f"Exporting {file_path} to DOCX with track changes...")
            repo = Repo('.')
            try:
                # Get the last committed version of this file
                old_md_content = repo.git.show(f"HEAD:{file_path}")
                generate_redline_docx(old_md_content, new_md_content, output_path)
            except Exception as e:
                click.echo(f"Failed to generate redline: {e}. Falling back to clean export.", err=True)
                pypandoc.convert_text(new_md_content, 'docx', format='md', outputfile=output_path)
        else:
            click.echo(f"Exporting {file_path} to DOCX...")
            pypandoc.convert_text(new_md_content, 'docx', format='md', outputfile=output_path)

    click.echo(f"Exported to {output_path}")

@cli.command()
@click.argument('input_path')
@click.option('--author-email', required=True, help='Email of the counterparty who sent the document.')
@click.option('--author-name', required=True, help='Name of the counterparty who sent the document.')
def ingest(input_path, author_email, author_name):
    """Ingest a PDF or DOCX from a counterparty."""
    if not os.path.exists(input_path):
        click.echo(f"Error: File {input_path} not found.", err=True)
        return

    repo = Repo('.')
    click.echo(f"Ingesting {input_path} from {author_name} <{author_email}>...")
    
    raw_text = ""
    if input_path.endswith('.pdf'):
        # 1. OCR or Extraction
        try:
            pages = convert_from_path(input_path)
            for page in pages:
                raw_text += pytesseract.image_to_string(page)
        except Exception as e:
            click.echo(f"OCR failed or not available: {e}. Trying simple text extraction...", err=True)
            # Placeholder for simple text extraction if OCR fails
            # In a real tool, we might use PyPDF2 as a fallback
            raw_text = f"Fallback: Content from {input_path}"
    
    elif input_path.endswith('.docx'):
        # 2. DOCX Ingestion
        # Use pypandoc to convert DOCX to MD for the LLM to clean up
        raw_text = pypandoc.convert_file(input_path, 'md')

    # 3. LLM Cleanup
    click.echo("Cleaning up text using LLM...")
    clean_markdown = cleanup_ocr_text(raw_text)

    # 4. Save to Workspace
    target_md = os.path.splitext(os.path.basename(input_path))[0] + ".md"
    with open(target_md, 'w') as f:
        f.write(clean_markdown)

    # 5. Git Commit with attribution
    repo.index.add([target_md])
    author = f"{author_name} <{author_email}>"
    repo.index.commit(f"Counterparty ingestion: {input_path}", author=author)
    
    click.echo(f"Ingested and committed to {target_md} with author {author}")

@cli.command()
def sync():
    """Background sync with the remote repository."""
    repo = Repo('.')
    if repo.remotes:
        click.echo("Syncing with remote...")
        try:
            repo.remotes.origin.push()
            click.echo("Sync complete.")
        except Exception as e:
            click.echo(f"Push failed: {e}. Changes queued for next sync.")
    else:
        click.echo("No remote repository configured. Skipping sync.")

if __name__ == '__main__':
    cli()
