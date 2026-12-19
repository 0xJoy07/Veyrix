#!/usr/bin/env python3
"""
Documentation Processing Script
Reads the sample DOCX file, humanizes the content, removes AI language patterns,
and creates a clean software engineering documentation.
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import re
import os

def remove_ai_language(text):
    """
    Remove AI-specific language patterns and make text more natural and human-like.
    """
    # Common AI phrases to remove or replace
    ai_patterns = {
        r'\b(it\'s worth noting|it should be noted|notably)\b': '',
        r'\b(it\'s important to understand|it\'s crucial to)\b': '',
        r'\b(one should|one must|one can)\b': 'you can',
        r'\b(let\'s explore|let\'s examine|let\'s consider)\b': 'we\'ll examine',
        r'\b(in this document|in this section)\b': '',
        r'\b(furthermore|moreover|additionally)\b': 'also',
        r'\b(it is imperative|it is essential)\b': 'it\'s important',
        r'\b(utilize|utilization)\b': 'use',
        r'\b(leverage)\b': 'use',
        r'\b(robust)\b': 'strong',
        r'\b(paradigm)\b': 'model',
        r'\b(facilitate)\b': 'help',
        r'\b(in order to)\b': 'to',
        r'\b(prior to)\b': 'before',
        r'\b(subsequent to)\b': 'after',
        r'\b(commence)\b': 'start',
        r'\b(terminate)\b': 'end',
        r'\b(ascertain)\b': 'find out',
        r'\b(endeavor)\b': 'try',
        r'\b(optimal)\b': 'best',
    }
    
    # Apply replacements
    for pattern, replacement in ai_patterns.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    # Clean up extra spaces
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    return text

def humanize_content(text):
    """
    Make content more conversational and natural.
    """
    # Make sentences more direct
    text = remove_ai_language(text)
    
    # Remove redundant phrases
    text = re.sub(r'\s*,\s*which\s+is\s+', ', ', text)
    text = re.sub(r'\s+that\s+is\s+to\s+say\s*,?\s*', ' - ', text)
    
    return text

def copy_paragraph_format(source_para, target_para):
    """
    Copy formatting from source paragraph to target paragraph.
    """
    # Copy paragraph format
    target_para.alignment = source_para.alignment
    target_para.paragraph_format.left_indent = source_para.paragraph_format.left_indent
    target_para.paragraph_format.right_indent = source_para.paragraph_format.right_indent
    target_para.paragraph_format.first_line_indent = source_para.paragraph_format.first_line_indent
    target_para.paragraph_format.space_before = source_para.paragraph_format.space_before
    target_para.paragraph_format.space_after = source_para.paragraph_format.space_after
    target_para.paragraph_format.line_spacing = source_para.paragraph_format.line_spacing
    target_para.paragraph_format.keep_together = source_para.paragraph_format.keep_together
    target_para.paragraph_format.keep_with_next = source_para.paragraph_format.keep_with_next
    
    if source_para.style:
        target_para.style = source_para.style

def copy_run_format(source_run, target_run):
    """
    Copy formatting from source run to target run.
    """
    target_run.bold = source_run.bold
    target_run.italic = source_run.italic
    target_run.underline = source_run.underline
    target_run.font.size = source_run.font.size
    target_run.font.name = source_run.font.name
    target_run.font.color.rgb = source_run.font.color.rgb

def process_document(input_path, output_path):
    """
    Process the input document and create a humanized version.
    """
    print(f"Reading document: {input_path}")
    source_doc = Document(input_path)
    
    # Create new document
    new_doc = Document()
    
    # Copy core properties but clear metadata
    new_doc.core_properties.title = "Software Engineering Documentation"
    new_doc.core_properties.author = "Engineering Team"
    new_doc.core_properties.comments = ""
    
    print("Processing content...")
    
    # Process each paragraph
    for source_para in source_doc.paragraphs:
        # Skip empty paragraphs
        if not source_para.text.strip():
            new_doc.add_paragraph()
            continue
        
        # Humanize the text
        humanized_text = humanize_content(source_para.text)
        
        # Skip if text becomes empty after humanization
        if not humanized_text.strip():
            continue
        
        # Create new paragraph
        new_para = new_doc.add_paragraph()
        
        # Copy paragraph formatting
        copy_paragraph_format(source_para, new_para)
        
        # Process runs to preserve inline formatting
        for source_run in source_para.runs:
            if source_run.text.strip():
                # Humanize run text
                run_text = humanize_content(source_run.text)
                if run_text.strip():
                    new_run = new_para.add_run(run_text)
                    copy_run_format(source_run, new_run)
    
    # Process tables
    for source_table in source_doc.tables:
        # Create table with same dimensions
        new_table = new_doc.add_table(rows=len(source_table.rows), cols=len(source_table.columns))
        new_table.style = source_table.style
        
        # Copy table content
        for i, source_row in enumerate(source_table.rows):
            for j, source_cell in enumerate(source_row.cells):
                target_cell = new_table.rows[i].cells[j]
                
                # Process each paragraph in cell
                for para_idx, source_para in enumerate(source_cell.paragraphs):
                    if para_idx == 0:
                        target_para = target_cell.paragraphs[0]
                    else:
                        target_para = target_cell.add_paragraph()
                    
                    humanized_text = humanize_content(source_para.text)
                    copy_paragraph_format(source_para, target_para)
                    
                    for source_run in source_para.runs:
                        if source_run.text.strip():
                            run_text = humanize_content(source_run.text)
                            if run_text.strip():
                                new_run = target_para.add_run(run_text)
                                copy_run_format(source_run, new_run)
    
    print(f"Saving document: {output_path}")
    new_doc.save(output_path)
    print("✓ Document processed successfully!")
    print(f"  - AI language patterns removed")
    print(f"  - Content humanized")
    print(f"  - Metadata cleared")
    print(f"  - Original layout preserved")

def main():
    # Set up paths
    input_file = "sampleDocu (1).docx"
    output_dir = "engineering_docs"
    output_file = os.path.join(output_dir, "Software_Engineering_Documentation.docx")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found!")
        return
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Process the document
    process_document(input_file, output_file)
    
    print(f"\nOutput file created: {output_file}")

if __name__ == "__main__":
    main()
