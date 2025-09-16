"""
AI Processing module for simplifying PDF chapters
"""
import os
import json
import logging
from typing import Dict, List, Optional
from pathlib import Path
import PyPDF2
import anthropic
from openai import OpenAI

from config.config import ANTHROPIC_API_KEY, OPENAI_API_KEY, DEFAULT_MODEL, MAX_TOKENS, TEMPERATURE, AI_DIR

class AIProcessor:
    """Handles AI processing of PDF chapters for simplification"""

    def __init__(self, model: str = DEFAULT_MODEL, api_key: str = None):
        self.model = model
        self.logger = logging.getLogger(__name__)

        # Initialize appropriate client based on model
        if "claude" in model.lower():
            self.client = anthropic.Anthropic(api_key=api_key or ANTHROPIC_API_KEY)
            self.client_type = "anthropic"
        elif "gpt" in model.lower():
            self.client = OpenAI(api_key=api_key or OPENAI_API_KEY)
            self.client_type = "openai"
        else:
            raise ValueError(f"Unsupported model: {model}")

        self.simplification_prompt = self._get_simplification_prompt()

    def _get_simplification_prompt(self) -> str:
        """Get the comprehensive simplification prompt"""
        return """
You are an expert educational content simplifier. Your task is to transform complex academic/technical content into clear, student-friendly study notes.

**STRICT OUTPUT FORMAT REQUIREMENTS:**

Your response must be in this EXACT Markdown format:

# Chapter Title

## One-Line Idea
[Single sentence capturing the core concept]

## Why It Matters
[2-3 sentences explaining real-world importance and relevance]

## Key Ideas

### [Heading 1]
- **[Key Term]**: [Simple definition with example]
- **[Key Term]**: [Simple definition with example]
- [Important concept explanation in simple language]

### [Heading 2]
- **[Key Term]**: [Simple definition with example]
- [Important concept explanation in simple language]

[Continue for all major headings...]

## Glossary
1. **[Term]**: [Definition] (Page X)
2. **[Term]**: [Definition] (Page X)
[Maximum 20 terms, each with page reference]

## Practice Questions

**Question 1:** [Question text]
**Answer:** [Clear, complete answer]

**Question 2:** [Question text]
**Answer:** [Clear, complete answer]

[Include 3-5 questions with complete answers]

---

**CONTENT RULES:**
- Use simple English (8th-grade reading level)
- Break down complex concepts into digestible bullet points
- Include concrete examples for abstract concepts
- Bold all important terms
- Keep paragraphs under 3 sentences
- Make connections between ideas clear
- Include page references where possible

**WHAT TO EXTRACT:**
- Chapter title and main headings
- Key vocabulary and definitions
- Important diagrams/figures (describe them)
- Bolded or highlighted text
- Summary points
- Examples and case studies

**WHAT TO AVOID:**
- Long, dense paragraphs
- Technical jargon without explanation
- Redundant information
- Minor details that don't support main ideas
- Empty sections

Now process the following chapter content:

"""

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text content from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""

                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text += f"\n--- Page {page_num + 1} ---\n"
                        text += page.extract_text()
                    except Exception as e:
                        self.logger.warning(f"Failed to extract page {page_num + 1}: {e}")
                        continue

                return text
        except Exception as e:
            self.logger.error(f"Failed to extract text from {pdf_path}: {e}")
            raise

    def _call_anthropic_api(self, text_content: str) -> str:
        """Call Anthropic Claude API"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": self.simplification_prompt + text_content
                }]
            )
            return message.content[0].text
        except Exception as e:
            self.logger.error(f"Anthropic API call failed: {e}")
            raise

    def _call_openai_api(self, text_content: str) -> str:
        """Call OpenAI GPT API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": "You are an expert educational content simplifier."
                }, {
                    "role": "user",
                    "content": self.simplification_prompt + text_content
                }],
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"OpenAI API call failed: {e}")
            raise

    def process_chapter(self, pdf_path: str, chapter_info: Dict = None) -> Dict:
        """
        Process a single chapter PDF and generate simplified content

        Args:
            pdf_path: Path to chapter PDF file
            chapter_info: Optional metadata about the chapter

        Returns:
            Dictionary containing processed content and metadata
        """
        self.logger.info(f"Processing chapter: {pdf_path}")

        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"Chapter PDF not found: {pdf_path}")

        try:
            # Extract text from PDF
            text_content = self.extract_text_from_pdf(pdf_path)

            if not text_content.strip():
                raise ValueError("No text content extracted from PDF")

            # Process with AI
            if self.client_type == "anthropic":
                simplified_content = self._call_anthropic_api(text_content)
            else:
                simplified_content = self._call_openai_api(text_content)

            # Create result dictionary
            result = {
                "source_file": pdf_path,
                "chapter_info": chapter_info or {},
                "original_text_length": len(text_content),
                "simplified_content": simplified_content,
                "simplified_length": len(simplified_content),
                "model_used": self.model,
                "processing_timestamp": self._get_timestamp()
            }

            self.logger.info(f"Chapter processed successfully: {os.path.basename(pdf_path)}")
            return result

        except Exception as e:
            self.logger.error(f"Failed to process chapter {pdf_path}: {e}")
            raise

    def save_markdown(self, result: Dict, output_dir: str = AI_DIR) -> str:
        """Save simplified content as Markdown file"""
        os.makedirs(output_dir, exist_ok=True)

        # Generate filename
        source_filename = os.path.basename(result["source_file"])
        base_name = os.path.splitext(source_filename)[0]
        markdown_filename = f"{base_name}_simplified.md"
        markdown_path = os.path.join(output_dir, markdown_filename)

        # Save content
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(result["simplified_content"])

        # Save metadata
        metadata_filename = f"{base_name}_metadata.json"
        metadata_path = os.path.join(output_dir, metadata_filename)

        metadata = {k: v for k, v in result.items() if k != "simplified_content"}
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)

        self.logger.info(f"Markdown saved: {markdown_path}")
        return markdown_path

    def process_all_chapters(self, chapters_index_path: str,
                           output_dir: str = AI_DIR) -> List[Dict]:
        """
        Process all chapters from a chapters index file

        Args:
            chapters_index_path: Path to chapters.json file
            output_dir: Directory to save processed content

        Returns:
            List of processing results
        """
        if not os.path.exists(chapters_index_path):
            raise FileNotFoundError(f"Chapters index not found: {chapters_index_path}")

        with open(chapters_index_path, 'r') as f:
            chapters_data = json.load(f)

        results = []
        total_chapters = len(chapters_data["chapters"])

        self.logger.info(f"Processing {total_chapters} chapters...")

        for i, chapter_info in enumerate(chapters_data["chapters"], 1):
            try:
                self.logger.info(f"Processing chapter {i}/{total_chapters}: {chapter_info['filename']}")

                # Process chapter
                result = self.process_chapter(chapter_info["full_path"], chapter_info)

                # Save as markdown
                markdown_path = self.save_markdown(result, output_dir)
                result["markdown_path"] = markdown_path

                results.append(result)

            except Exception as e:
                self.logger.error(f"Failed to process chapter {i}: {e}")
                # Continue with other chapters
                continue

        self.logger.info(f"Completed processing: {len(results)}/{total_chapters} chapters successful")
        return results

    def validate_output(self, content: str) -> Dict[str, bool]:
        """Validate that the simplified content meets quality requirements"""
        validation = {
            "has_title": "# " in content,
            "has_one_line_idea": "## One-Line Idea" in content,
            "has_why_matters": "## Why It Matters" in content,
            "has_key_ideas": "## Key Ideas" in content,
            "has_glossary": "## Glossary" in content,
            "has_practice_questions": "## Practice Questions" in content,
            "glossary_under_limit": True,
            "no_empty_sections": True
        }

        # Check glossary limit
        if "## Glossary" in content:
            glossary_section = content.split("## Glossary")[1].split("##")[0]
            glossary_items = [line for line in glossary_section.split('\n') if line.strip().startswith('1.') or line.strip().startswith(str)]
            validation["glossary_under_limit"] = len(glossary_items) <= 20

        # Check for empty sections
        sections = ["One-Line Idea", "Why It Matters", "Key Ideas", "Glossary", "Practice Questions"]
        for section in sections:
            if f"## {section}" in content:
                section_content = content.split(f"## {section}")[1].split("##")[0].strip()
                if not section_content:
                    validation["no_empty_sections"] = False
                    break

        return validation

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        import time
        return time.strftime("%Y-%m-%d %H:%M:%S")


def process_chapters_batch(chapters_index_path: str, model: str = DEFAULT_MODEL,
                          output_dir: str = AI_DIR) -> List[Dict]:
    """
    Convenience function to process all chapters in batch

    Args:
        chapters_index_path: Path to chapters.json file
        model: AI model to use
        output_dir: Output directory for processed content

    Returns:
        List of processing results
    """
    processor = AIProcessor(model=model)
    return processor.process_all_chapters(chapters_index_path, output_dir)