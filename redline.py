import difflib
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def add_tracked_insertion(paragraph, text):
    """Add tracked insertion to a paragraph."""
    ins = OxmlElement('w:ins')
    # Use a dummy author and date for now
    ins.set(qn('w:author'), 'DocuFlow')
    ins.set(qn('w:date'), '2026-03-23T12:00:00Z')
    
    r = OxmlElement('w:r')
    t = OxmlElement('w:t')
    t.text = text
    r.append(t)
    ins.append(r)
    paragraph._p.append(ins)

def add_tracked_deletion(paragraph, text):
    """Add tracked deletion to a paragraph."""
    del_elt = OxmlElement('w:del')
    del_elt.set(qn('w:author'), 'DocuFlow')
    del_elt.set(qn('w:date'), '2026-03-23T12:00:00Z')
    
    r = OxmlElement('w:r')
    # Deletions in Word use w:delText
    del_text = OxmlElement('w:delText')
    del_text.text = text
    r.append(del_text)
    del_elt.append(r)
    paragraph._p.append(del_elt)

def generate_redline_docx(old_text, new_text, output_path):
    """Generate a DOCX with track changes showing diff from old to new."""
    doc = Document()
    
    # Very simple line-based diff for the prototype
    # For a real product, we'd want word-level or character-level diffs
    diff = difflib.ndiff(old_text.splitlines(), new_text.splitlines())
    
    for line in diff:
        p = doc.add_paragraph()
        if line.startswith('  '):
            p.add_run(line[2:])
        elif line.startswith('+ '):
            add_tracked_insertion(p, line[2:])
        elif line.startswith('- '):
            add_tracked_deletion(p, line[2:])
        elif line.startswith('? '):
            continue # Skip hint lines
            
    doc.save(output_path)
