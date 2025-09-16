---
description: Create a simple project that Transform Difficult Books & Research Papers into Digestible Knowledge
allowed-tools: Read, Write, Edit, MultiEdit, Bash, Glob, Grep, WebFetch, WebSearch
---


### Purpose
A lightweight, reproducible workflow that:
- Splits a book/PDF by chapter,
- Sends each chapter to AI with strict simple-English rules,
- Produces clean, printer-ready PDFs (and .docx if needed), plus a combined “Full Notes” PDF.


## Build
-  Upload PDF split the PDF by using I LOVE PDF API syntax
```
- Accepted values:
  ranges: define different ranges of pages, {ranges} parameter is required.
  fixed_range: define a fixed range of pages to split the PDF., {fixed_range} parameter is required.
  remove_pages: remove pages from a PDF, {remove_pages} parameter is required.
  filesize: split pdf in multiples pdf files with a maximum filesize per page range.
  Default: ranges

ranges string:
  Page ranges to split the files. Every range will be saved as a different PDF file.
  Example format: 1,5,10-14

fixed_range integer:
  Page ranges to split the files. Every range will be saved as a different PDF file.
  Default: 1

remove_pages string:
  Pages to remove from a PDF. Accepted format: 1,4,8-12,16.

merge_after boolean:
  Merge all ranges after being split. This param takes effect only when {mode} is range.
  Default: false

- Save that Chapter into pdf

- Give that chapter pdf to AI to process
- AI will make a simplefied Version of that book that will be easy to learn and remember
- Save that simplefied version into PDF

```
## Variables
PROJECT_NAME: ${1:-simplfied-app} # simpliefied-app
TECH_STACK: ${2:-react} # react, python, node
DEMO_TYPE: ${3:-frontend} # frontend, backend, fullstack, api
OUTPUT_DIR: ./output
SPLIT_DIR: ./output/split
FINAL_DIR: ./output/final
DEMO_PORT: 3000
BUILD_TIME: $(date +"%Y-%m-%d %H:%M")


## Workflow
- Upload the original book/research PDF to the system
- Split the PDF chapter-wise using iLovePDF API or a local splitter:
  - ranges: specify exact page ranges (e.g., 1-22,23-48)
  - fixed_range: split into equal parts (e.g., every 20 pages)
  - remove_pages: cut out unnecessary pages (index, ads, blank)
  - Save each chapter PDF in ${SPLIT_DIR}
- Generate an index file (chapters.json) listing chapter numbers, filenames, and page ranges
- For each chapter PDF:
  - Send to AI with the Simplification Prompt
- AI extracts:
  - Chapter title, headings, subheadings
  - Key diagrams, figures, and tables
  - Important bolded terms and summaries
  - Produces student-friendly notes in simple English with examples
  - Save raw output as Markdown in ${OUTPUT_DIR}/ai
- Convert Markdown notes into:
  - Clean PDF (using Pandoc/LaTeX)
  - Word DOCX (if needed for editing)
  - Merge all chapter note PDFs into a single Full Notes PDF for the whole book
- Run automated checks:
  - Every section (One-Line Idea, Why It Matters, Key Ideas, etc.) is present
  - Glossary ≤ 20 terms
  - Practice questions include answers
  - No empty sections, no overlong paragraphs
  - Store logs, metrics, and final outputs in their respective folders for traceability


## Report
Show list of all generated chapter PDFs with page ranges
  Display simplified notes produced for each chapter:
  One-Line Idea
  Key Ideas (bullets per heading)
  Glossary terms with page references
  Practice questions + answers
  Provide directory of outputs:
  Raw Markdown notes
  Clean PDFs
  Combined Full Notes PDF
  Document diagrams/tables extracted with page references

Summarize statistics:
  Total chapters processed
  Pages simplified
  Token usage (if using an API)
  Average output length per chapter
  Record build time and processing time per chapter
  Show before/after sample:
  Original textbook passage vs. simplified student note

Generate a dashboard summary:
  % chapters completed
  Output files produced
  Any warnings (missing headings, skipped figures, etc.)
  Include troubleshooting notes:
  What to do if split fails
  What to do if AI output is incomplete
  Provide final deliverables:
  Chapter-wise PDFs
  Merged Full Notes PDF
  Index file of chapter mapping (chapters.json)
  Log file of run details

