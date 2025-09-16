"""
Quality Checker module for validating simplified content
"""
import os
import json
import re
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path

from config.config import MAX_GLOSSARY_TERMS, MIN_SECTIONS_REQUIRED, MAX_PARAGRAPH_LENGTH

class QualityChecker:
    """Validates quality and completeness of simplified content"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.required_sections = MIN_SECTIONS_REQUIRED
        self.max_glossary = MAX_GLOSSARY_TERMS
        self.max_paragraph_length = MAX_PARAGRAPH_LENGTH

    def check_markdown_structure(self, content: str) -> Dict[str, any]:
        """Check if markdown content has proper structure"""
        checks = {
            "has_title": False,
            "has_one_line_idea": False,
            "has_why_matters": False,
            "has_key_ideas": False,
            "has_glossary": False,
            "has_practice_questions": False,
            "title_count": 0,
            "heading_count": 0,
            "subheading_count": 0
        }

        lines = content.split('\n')

        for line in lines:
            line = line.strip()

            # Check for title (# heading)
            if line.startswith('# ') and not line.startswith('## '):
                checks["has_title"] = True
                checks["title_count"] += 1

            # Check for main headings (## heading)
            elif line.startswith('## '):
                checks["heading_count"] += 1
                heading_text = line.replace('## ', '').lower()

                if 'one-line idea' in heading_text:
                    checks["has_one_line_idea"] = True
                elif 'why it matters' in heading_text:
                    checks["has_why_matters"] = True
                elif 'key ideas' in heading_text:
                    checks["has_key_ideas"] = True
                elif 'glossary' in heading_text:
                    checks["has_glossary"] = True
                elif 'practice questions' in heading_text:
                    checks["has_practice_questions"] = True

            # Check for subheadings (### heading)
            elif line.startswith('### '):
                checks["subheading_count"] += 1

        return checks

    def check_glossary_compliance(self, content: str) -> Dict[str, any]:
        """Check glossary section compliance"""
        glossary_check = {
            "has_glossary": False,
            "glossary_item_count": 0,
            "under_limit": True,
            "has_page_references": False,
            "properly_formatted": True,
            "items": []
        }

        if "## Glossary" not in content:
            return glossary_check

        glossary_check["has_glossary"] = True

        # Extract glossary section
        try:
            glossary_section = content.split("## Glossary")[1].split("##")[0]
        except IndexError:
            # Glossary is the last section
            glossary_section = content.split("## Glossary")[1]

        # Find glossary items (numbered list format)
        glossary_lines = [line.strip() for line in glossary_section.split('\n') if line.strip()]

        for line in glossary_lines:
            # Look for numbered items: "1. **Term**: Definition (Page X)"
            if re.match(r'^\d+\.', line):
                glossary_check["glossary_item_count"] += 1

                # Check formatting
                if not ('**' in line and ':' in line):
                    glossary_check["properly_formatted"] = False

                # Check for page reference
                if re.search(r'\(Page \d+\)', line):
                    glossary_check["has_page_references"] = True

                glossary_check["items"].append(line)

        # Check if under limit
        glossary_check["under_limit"] = glossary_check["glossary_item_count"] <= self.max_glossary

        return glossary_check

    def check_practice_questions(self, content: str) -> Dict[str, any]:
        """Check practice questions section"""
        questions_check = {
            "has_practice_section": False,
            "question_count": 0,
            "answer_count": 0,
            "questions_have_answers": True,
            "properly_formatted": True,
            "questions": []
        }

        if "## Practice Questions" not in content:
            return questions_check

        questions_check["has_practice_section"] = True

        # Extract practice questions section
        try:
            questions_section = content.split("## Practice Questions")[1].split("##")[0]
        except IndexError:
            questions_section = content.split("## Practice Questions")[1]

        lines = questions_section.split('\n')

        current_question = None
        for line in lines:
            line = line.strip()

            # Look for questions: "**Question X:**"
            if re.match(r'^\*\*Question \d+:\*\*', line):
                questions_check["question_count"] += 1
                current_question = {
                    "question": line,
                    "answer": None
                }

            # Look for answers: "**Answer:**"
            elif line.startswith('**Answer:**') and current_question:
                questions_check["answer_count"] += 1
                current_question["answer"] = line
                questions_check["questions"].append(current_question)
                current_question = None

        # Check if all questions have answers
        questions_check["questions_have_answers"] = (
            questions_check["question_count"] == questions_check["answer_count"]
        )

        return questions_check

    def check_content_quality(self, content: str) -> Dict[str, any]:
        """Check overall content quality"""
        quality_check = {
            "total_length": len(content),
            "word_count": len(content.split()),
            "paragraph_count": 0,
            "overly_long_paragraphs": 0,
            "has_bold_terms": False,
            "has_bullet_points": False,
            "empty_sections": [],
            "reading_level_estimate": "unknown"
        }

        lines = content.split('\n')
        current_paragraph = ""
        current_section = ""

        for line in lines:
            stripped_line = line.strip()

            # Track current section
            if stripped_line.startswith('## '):
                current_section = stripped_line.replace('## ', '')
                # Check if previous section was empty
                if current_paragraph.strip() == "" and current_section:
                    quality_check["empty_sections"].append(current_section)
                current_paragraph = ""

            # Build paragraphs
            elif stripped_line:
                current_paragraph += stripped_line + " "
            else:
                # End of paragraph
                if current_paragraph.strip():
                    quality_check["paragraph_count"] += 1
                    if len(current_paragraph) > self.max_paragraph_length:
                        quality_check["overly_long_paragraphs"] += 1
                current_paragraph = ""

            # Check for formatting elements
            if '**' in stripped_line:
                quality_check["has_bold_terms"] = True
            if stripped_line.startswith('- ') or stripped_line.startswith('* '):
                quality_check["has_bullet_points"] = True

        # Final paragraph check
        if current_paragraph.strip():
            quality_check["paragraph_count"] += 1
            if len(current_paragraph) > self.max_paragraph_length:
                quality_check["overly_long_paragraphs"] += 1

        # Estimate reading level (simple heuristic)
        avg_sentence_length = quality_check["word_count"] / max(content.count('.') + content.count('!') + content.count('?'), 1)
        if avg_sentence_length < 15:
            quality_check["reading_level_estimate"] = "easy"
        elif avg_sentence_length < 20:
            quality_check["reading_level_estimate"] = "moderate"
        else:
            quality_check["reading_level_estimate"] = "difficult"

        return quality_check

    def validate_file(self, markdown_path: str) -> Dict[str, any]:
        """Validate a single markdown file"""
        if not os.path.exists(markdown_path):
            raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

        with open(markdown_path, 'r', encoding='utf-8') as f:
            content = f.read()

        validation_result = {
            "file_path": markdown_path,
            "file_size": os.path.getsize(markdown_path),
            "validation_timestamp": self._get_timestamp(),
            "structure_check": self.check_markdown_structure(content),
            "glossary_check": self.check_glossary_compliance(content),
            "questions_check": self.check_practice_questions(content),
            "quality_check": self.check_content_quality(content),
            "overall_score": 0,
            "issues": [],
            "warnings": [],
            "passed": False
        }

        # Calculate overall score and identify issues
        self._calculate_score_and_issues(validation_result)

        return validation_result

    def _calculate_score_and_issues(self, validation_result: Dict):
        """Calculate overall score and identify issues"""
        score = 0
        max_score = 100
        issues = []
        warnings = []

        structure = validation_result["structure_check"]
        glossary = validation_result["glossary_check"]
        questions = validation_result["questions_check"]
        quality = validation_result["quality_check"]

        # Structure checks (40 points)
        if structure["has_title"]:
            score += 10
        else:
            issues.append("Missing main title")

        required_sections = [
            ("has_one_line_idea", "One-Line Idea", 5),
            ("has_why_matters", "Why It Matters", 5),
            ("has_key_ideas", "Key Ideas", 10),
            ("has_glossary", "Glossary", 5),
            ("has_practice_questions", "Practice Questions", 5)
        ]

        for check_key, section_name, points in required_sections:
            if structure[check_key]:
                score += points
            else:
                issues.append(f"Missing {section_name} section")

        # Glossary checks (20 points)
        if glossary["has_glossary"]:
            if glossary["properly_formatted"]:
                score += 10
            else:
                issues.append("Glossary items not properly formatted")

            if glossary["under_limit"]:
                score += 5
            else:
                issues.append(f"Too many glossary items ({glossary['glossary_item_count']} > {self.max_glossary})")

            if glossary["has_page_references"]:
                score += 5
            else:
                warnings.append("Glossary missing page references")

        # Questions checks (20 points)
        if questions["has_practice_section"]:
            if questions["question_count"] >= 3:
                score += 10
            elif questions["question_count"] > 0:
                score += 5
                warnings.append(f"Only {questions['question_count']} practice questions (recommend 3+)")
            else:
                issues.append("No practice questions found")

            if questions["questions_have_answers"]:
                score += 10
            else:
                issues.append("Some practice questions missing answers")

        # Quality checks (20 points)
        if quality["has_bold_terms"]:
            score += 5
        else:
            warnings.append("No bold terms found - consider highlighting key concepts")

        if quality["has_bullet_points"]:
            score += 5
        else:
            warnings.append("No bullet points found - consider using lists for clarity")

        if quality["overly_long_paragraphs"] == 0:
            score += 5
        else:
            warnings.append(f"{quality['overly_long_paragraphs']} paragraphs are too long")

        if quality["reading_level_estimate"] in ["easy", "moderate"]:
            score += 5
        else:
            warnings.append("Content may be too complex - consider simplifying")

        # Final scoring
        validation_result["overall_score"] = min(score, max_score)
        validation_result["issues"] = issues
        validation_result["warnings"] = warnings
        validation_result["passed"] = score >= 70 and len(issues) == 0

    def validate_all_files(self, ai_dir: str, output_report: str = None) -> Dict[str, any]:
        """Validate all markdown files in a directory"""
        if not os.path.exists(ai_dir):
            raise FileNotFoundError(f"AI directory not found: {ai_dir}")

        markdown_files = [f for f in os.listdir(ai_dir) if f.endswith('_simplified.md')]
        markdown_files.sort()

        validation_results = {
            "validation_timestamp": self._get_timestamp(),
            "total_files": len(markdown_files),
            "files_passed": 0,
            "files_failed": 0,
            "average_score": 0,
            "common_issues": {},
            "common_warnings": {},
            "file_results": []
        }

        total_score = 0

        self.logger.info(f"Validating {len(markdown_files)} markdown files...")

        for md_file in markdown_files:
            md_path = os.path.join(ai_dir, md_file)

            try:
                result = self.validate_file(md_path)
                validation_results["file_results"].append(result)

                total_score += result["overall_score"]

                if result["passed"]:
                    validation_results["files_passed"] += 1
                else:
                    validation_results["files_failed"] += 1

                # Track common issues and warnings
                for issue in result["issues"]:
                    validation_results["common_issues"][issue] = validation_results["common_issues"].get(issue, 0) + 1

                for warning in result["warnings"]:
                    validation_results["common_warnings"][warning] = validation_results["common_warnings"].get(warning, 0) + 1

            except Exception as e:
                self.logger.error(f"Failed to validate {md_file}: {e}")
                continue

        # Calculate averages
        if validation_results["total_files"] > 0:
            validation_results["average_score"] = total_score / validation_results["total_files"]

        # Save report if requested
        if output_report:
            self._save_validation_report(validation_results, output_report)

        self.logger.info(f"Validation completed: {validation_results['files_passed']}/{validation_results['total_files']} files passed")

        return validation_results

    def _save_validation_report(self, results: Dict, output_path: str):
        """Save validation report to file"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)

        self.logger.info(f"Validation report saved: {output_path}")

    def generate_quality_summary(self, validation_results: Dict) -> str:
        """Generate a human-readable quality summary"""
        summary = f"""
# Quality Validation Summary

**Overall Results:**
- Total files validated: {validation_results['total_files']}
- Files passed: {validation_results['files_passed']}
- Files failed: {validation_results['files_failed']}
- Average score: {validation_results['average_score']:.1f}/100
- Pass rate: {(validation_results['files_passed'] / max(validation_results['total_files'], 1) * 100):.1f}%

## Common Issues Found:
"""

        if validation_results["common_issues"]:
            for issue, count in sorted(validation_results["common_issues"].items(), key=lambda x: x[1], reverse=True):
                summary += f"- {issue}: {count} files\n"
        else:
            summary += "- No common issues found!\n"

        summary += "\n## Common Warnings:\n"

        if validation_results["common_warnings"]:
            for warning, count in sorted(validation_results["common_warnings"].items(), key=lambda x: x[1], reverse=True):
                summary += f"- {warning}: {count} files\n"
        else:
            summary += "- No common warnings!\n"

        summary += "\n## File-by-File Results:\n"

        for result in validation_results["file_results"]:
            filename = os.path.basename(result["file_path"])
            status = "✅ PASSED" if result["passed"] else "❌ FAILED"
            summary += f"- {filename}: {result['overall_score']}/100 {status}\n"

        return summary

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        import time
        return time.strftime("%Y-%m-%d %H:%M:%S")


def validate_quality(ai_dir: str, report_path: str = None) -> Dict:
    """
    Convenience function to validate all files and generate report

    Args:
        ai_dir: Directory containing markdown files
        report_path: Optional path for validation report

    Returns:
        Validation results dictionary
    """
    checker = QualityChecker()
    return checker.validate_all_files(ai_dir, report_path)