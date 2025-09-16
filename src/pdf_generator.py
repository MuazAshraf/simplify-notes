"""
PDF Generation module for converting Markdown to clean PDFs
"""
import os
import subprocess
import logging
from typing import List, Dict, Optional
from pathlib import Path
import json
import pypandoc
from docx import Document
from PyPDF2 import PdfWriter, PdfReader

from config.config import FINAL_DIR, INCLUDE_DOCX, INCLUDE_INDIVIDUAL_PDFS, INCLUDE_COMBINED_PDF

class PDFGenerator:
    """Handles conversion from Markdown to PDF and DOCX formats"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._ensure_dependencies()

    def _ensure_dependencies(self):
        """Ensure required dependencies are available"""
        try:
            # Check if pandoc is installed
            subprocess.run(["pandoc", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.logger.warning("Pandoc not found. Installing via pypandoc...")
            try:
                pypandoc.download_pandoc()
            except Exception as e:
                self.logger.error(f"Failed to install pandoc: {e}")
                raise

    def _get_pandoc_template(self) -> str:
        """Get LaTeX template for PDF generation"""
        return r"""
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=1in]{geometry}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{xcolor}
\usepackage{tcolorbox}
\usepackage{booktabs}
\usepackage{hyperref}

% Configure headers and footers
\pagestyle{fancy}
\fancyhf{}
\rhead{\thepage}
\lhead{Simplified Study Notes}

% Configure section formatting
\titleformat{\section}{\Large\bfseries\color{blue!70!black}}{\thesection}{1em}{}
\titleformat{\subsection}{\large\bfseries\color{blue!50!black}}{\thesubsection}{1em}{}

% Configure hyperlinks
\hypersetup{
    colorlinks=true,
    linkcolor=blue,
    filecolor=magenta,
    urlcolor=cyan,
}

% Define custom boxes for key sections
\newtcolorbox{keyidea}{
    colback=blue!5!white,
    colframe=blue!75!black,
    title=Key Concept
}

\newtcolorbox{glossarybox}{
    colback=green!5!white,
    colframe=green!75!black,
    title=Glossary Terms
}

\begin{document}
$body$
\end{document}
"""

    def markdown_to_pdf(self, markdown_path: str, output_dir: str = FINAL_DIR,
                       custom_name: str = None) -> str:
        """
        Convert Markdown file to PDF using Pandoc

        Args:
            markdown_path: Path to input Markdown file
            output_dir: Output directory for PDF
            custom_name: Custom filename (optional)

        Returns:
            Path to generated PDF
        """
        if not os.path.exists(markdown_path):
            raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

        os.makedirs(output_dir, exist_ok=True)

        # Determine output filename
        if custom_name:
            pdf_filename = f"{custom_name}.pdf"
        else:
            base_name = os.path.splitext(os.path.basename(markdown_path))[0]
            pdf_filename = f"{base_name}.pdf"

        pdf_path = os.path.join(output_dir, pdf_filename)

        try:
            # Create temporary template file
            template_path = os.path.join(output_dir, "template.tex")
            with open(template_path, 'w') as f:
                f.write(self._get_pandoc_template())

            # Convert using pypandoc
            pypandoc.convert_file(
                markdown_path,
                'pdf',
                outputfile=pdf_path,
                extra_args=[
                    '--template', template_path,
                    '--pdf-engine=pdflatex',
                    '--variable', 'geometry:margin=1in',
                    '--variable', 'fontsize:11pt',
                    '--variable', 'documentclass:article',
                    '--toc',
                    '--toc-depth=2'
                ]
            )

            # Clean up template
            if os.path.exists(template_path):
                os.remove(template_path)

            self.logger.info(f"PDF generated: {pdf_path}")
            return pdf_path

        except Exception as e:
            self.logger.error(f"Failed to convert {markdown_path} to PDF: {e}")
            raise

    def markdown_to_docx(self, markdown_path: str, output_dir: str = FINAL_DIR,
                        custom_name: str = None) -> str:
        """
        Convert Markdown file to DOCX using Pandoc

        Args:
            markdown_path: Path to input Markdown file
            output_dir: Output directory for DOCX
            custom_name: Custom filename (optional)

        Returns:
            Path to generated DOCX
        """
        if not os.path.exists(markdown_path):
            raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

        os.makedirs(output_dir, exist_ok=True)

        # Determine output filename
        if custom_name:
            docx_filename = f"{custom_name}.docx"
        else:
            base_name = os.path.splitext(os.path.basename(markdown_path))[0]
            docx_filename = f"{base_name}.docx"

        docx_path = os.path.join(output_dir, docx_filename)

        try:
            # Convert using pypandoc
            pypandoc.convert_file(
                markdown_path,
                'docx',
                outputfile=docx_path,
                extra_args=[
                    '--reference-doc', self._create_reference_docx(output_dir)
                ]
            )

            self.logger.info(f"DOCX generated: {docx_path}")
            return docx_path

        except Exception as e:
            self.logger.error(f"Failed to convert {markdown_path} to DOCX: {e}")
            raise

    def _create_reference_docx(self, output_dir: str) -> str:
        """Create a reference DOCX file with custom styles"""
        reference_path = os.path.join(output_dir, "reference.docx")

        if os.path.exists(reference_path):
            return reference_path

        # Create a basic reference document
        doc = Document()

        # Add styled paragraphs
        doc.add_heading('Sample Heading 1', level=1)
        doc.add_heading('Sample Heading 2', level=2)
        doc.add_paragraph('Sample paragraph text.')

        # Save reference document
        doc.save(reference_path)
        return reference_path

    def merge_pdfs(self, pdf_files: List[str], output_path: str,
                  title_page: str = None) -> str:
        """
        Merge multiple PDF files into a single document

        Args:
            pdf_files: List of PDF file paths to merge
            output_path: Path for the merged PDF
            title_page: Optional path to title page PDF

        Returns:
            Path to merged PDF
        """
        self.logger.info(f"Merging {len(pdf_files)} PDFs into {output_path}")

        merger = PdfWriter()

        try:
            # Add title page if provided
            if title_page and os.path.exists(title_page):
                with open(title_page, 'rb') as f:
                    title_reader = PdfReader(f)
                    for page in title_reader.pages:
                        merger.add_page(page)

            # Add all PDF files
            for pdf_file in pdf_files:
                if not os.path.exists(pdf_file):
                    self.logger.warning(f"PDF file not found, skipping: {pdf_file}")
                    continue

                with open(pdf_file, 'rb') as f:
                    pdf_reader = PdfReader(f)
                    for page in pdf_reader.pages:
                        merger.add_page(page)

            # Write merged PDF
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)

            self.logger.info(f"Successfully merged PDF: {output_path}")
            return output_path

        except Exception as e:
            self.logger.error(f"Failed to merge PDFs: {e}")
            raise

    def create_title_page(self, title: str, subtitle: str = None,
                         author: str = "AI Simplified",
                         output_path: str = None) -> str:
        """Create a title page PDF"""
        if output_path is None:
            output_path = os.path.join(FINAL_DIR, "title_page.pdf")

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Create title page markdown
        title_md = f"""
---
title: "{title}"
subtitle: "{subtitle or 'Simplified Study Notes'}"
author: "{author}"
date: "Generated on {self._get_current_date()}"
geometry: margin=1in
fontsize: 12pt
documentclass: article
---

\\newpage
"""

        # Save temporary markdown
        temp_md = os.path.join(os.path.dirname(output_path), "temp_title.md")
        with open(temp_md, 'w') as f:
            f.write(title_md)

        try:
            # Convert to PDF
            pypandoc.convert_file(
                temp_md,
                'pdf',
                outputfile=output_path,
                extra_args=[
                    '--pdf-engine=pdflatex',
                    '--variable', 'geometry:margin=1in'
                ]
            )

            # Clean up temp file
            if os.path.exists(temp_md):
                os.remove(temp_md)

            return output_path

        except Exception as e:
            self.logger.error(f"Failed to create title page: {e}")
            raise

    def process_all_markdown_files(self, ai_dir: str, final_dir: str = FINAL_DIR) -> Dict:
        """
        Process all markdown files from AI processing into final PDFs

        Args:
            ai_dir: Directory containing markdown files
            final_dir: Directory for final outputs

        Returns:
            Dictionary with processing results
        """
        if not os.path.exists(ai_dir):
            raise FileNotFoundError(f"AI directory not found: {ai_dir}")

        os.makedirs(final_dir, exist_ok=True)

        # Find all markdown files
        markdown_files = [f for f in os.listdir(ai_dir) if f.endswith('_simplified.md')]
        markdown_files.sort()  # Sort for consistent order

        results = {
            "individual_pdfs": [],
            "individual_docx": [],
            "combined_pdf": None,
            "title_page": None,
            "processing_summary": {}
        }

        self.logger.info(f"Processing {len(markdown_files)} markdown files...")

        # Process individual files
        for md_file in markdown_files:
            md_path = os.path.join(ai_dir, md_file)
            base_name = os.path.splitext(md_file)[0].replace('_simplified', '')

            try:
                # Generate individual PDF
                if INCLUDE_INDIVIDUAL_PDFS:
                    pdf_path = self.markdown_to_pdf(md_path, final_dir, base_name)
                    results["individual_pdfs"].append(pdf_path)

                # Generate individual DOCX
                if INCLUDE_DOCX:
                    docx_path = self.markdown_to_docx(md_path, final_dir, base_name)
                    results["individual_docx"].append(docx_path)

            except Exception as e:
                self.logger.error(f"Failed to process {md_file}: {e}")
                continue

        # Create combined PDF
        if INCLUDE_COMBINED_PDF and results["individual_pdfs"]:
            try:
                # Create title page
                title_page_path = self.create_title_page(
                    "Complete Study Notes",
                    "Simplified Learning Material",
                    output_path=os.path.join(final_dir, "title_page.pdf")
                )
                results["title_page"] = title_page_path

                # Merge all PDFs
                combined_path = os.path.join(final_dir, "Complete_Study_Notes.pdf")
                merged_pdf = self.merge_pdfs(
                    results["individual_pdfs"],
                    combined_path,
                    title_page_path
                )
                results["combined_pdf"] = merged_pdf

            except Exception as e:
                self.logger.error(f"Failed to create combined PDF: {e}")

        # Generate processing summary
        results["processing_summary"] = {
            "total_markdown_files": len(markdown_files),
            "individual_pdfs_generated": len(results["individual_pdfs"]),
            "individual_docx_generated": len(results["individual_docx"]),
            "combined_pdf_generated": results["combined_pdf"] is not None,
            "processing_timestamp": self._get_current_date()
        }

        self.logger.info("PDF generation completed successfully")
        return results

    def _get_current_date(self) -> str:
        """Get current date formatted"""
        import datetime
        return datetime.datetime.now().strftime("%Y-%m-%d")


def generate_final_outputs(ai_dir: str, final_dir: str = FINAL_DIR) -> Dict:
    """
    Convenience function to generate all final outputs

    Args:
        ai_dir: Directory containing AI-processed markdown files
        final_dir: Directory for final outputs

    Returns:
        Dictionary with generation results
    """
    generator = PDFGenerator()
    return generator.process_all_markdown_files(ai_dir, final_dir)