"""
Reporting and Dashboard module for the PDF Simplification Workflow
"""
import os
import json
import logging
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from jinja2 import Template

from config.config import LOGS_DIR, OUTPUT_DIR

class WorkflowReporter:
    """Generates comprehensive reports and dashboards for the simplification workflow"""

    def __init__(self, logs_dir: str = LOGS_DIR):
        self.logs_dir = logs_dir
        self.logger = logging.getLogger(__name__)
        os.makedirs(logs_dir, exist_ok=True)

    def create_workflow_report(self,
                             splitting_results: Dict = None,
                             processing_results: List[Dict] = None,
                             generation_results: Dict = None,
                             validation_results: Dict = None,
                             output_file: str = None) -> str:
        """Create comprehensive workflow report"""

        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(self.logs_dir, f"workflow_report_{timestamp}.html")

        # Compile all data
        report_data = {
            "generation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "splitting": splitting_results or {},
            "processing": processing_results or [],
            "generation": generation_results or {},
            "validation": validation_results or {},
            "statistics": self._calculate_statistics(splitting_results, processing_results, generation_results, validation_results)
        }

        # Generate HTML report
        html_content = self._generate_html_report(report_data)

        # Save report
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        self.logger.info(f"Workflow report generated: {output_file}")
        return output_file

    def _calculate_statistics(self, splitting_results, processing_results, generation_results, validation_results) -> Dict:
        """Calculate workflow statistics"""
        stats = {
            "total_chapters": 0,
            "processing_success_rate": 0,
            "average_processing_time": 0,
            "total_pages_processed": 0,
            "average_simplification_ratio": 0,
            "quality_pass_rate": 0,
            "total_output_files": 0,
            "workflow_duration": "N/A"
        }

        # Splitting statistics
        if splitting_results:
            stats["total_chapters"] = len(splitting_results.get("output_files", []))

        # Processing statistics
        if processing_results:
            successful_processing = len([r for r in processing_results if "simplified_content" in r])
            stats["processing_success_rate"] = (successful_processing / max(len(processing_results), 1)) * 100

            # Calculate simplification ratio
            ratios = []
            for result in processing_results:
                if "original_text_length" in result and "simplified_length" in result:
                    original_len = result["original_text_length"]
                    simplified_len = result["simplified_length"]
                    if original_len > 0:
                        ratios.append(simplified_len / original_len)

            if ratios:
                stats["average_simplification_ratio"] = sum(ratios) / len(ratios)

        # Generation statistics
        if generation_results and "processing_summary" in generation_results:
            summary = generation_results["processing_summary"]
            stats["total_output_files"] = (
                summary.get("individual_pdfs_generated", 0) +
                summary.get("individual_docx_generated", 0) +
                (1 if summary.get("combined_pdf_generated", False) else 0)
            )

        # Validation statistics
        if validation_results:
            total_files = validation_results.get("total_files", 0)
            passed_files = validation_results.get("files_passed", 0)
            if total_files > 0:
                stats["quality_pass_rate"] = (passed_files / total_files) * 100

        return stats

    def _generate_html_report(self, report_data: Dict) -> str:
        """Generate HTML report content"""
        template_str = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF Simplification Workflow Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .section { background: white; padding: 20px; margin-bottom: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }
        .stat-card { background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; border-left: 4px solid #007bff; }
        .stat-value { font-size: 2em; font-weight: bold; color: #007bff; }
        .stat-label { color: #666; margin-top: 5px; }
        .success { color: #28a745; }
        .warning { color: #ffc107; }
        .error { color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; }
        .progress-bar { background-color: #e9ecef; border-radius: 4px; overflow: hidden; }
        .progress-fill { background-color: #007bff; height: 20px; transition: width 0.3s ease; }
        .file-list { max-height: 300px; overflow-y: auto; }
        .timestamp { color: #666; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="header">
        <h1>📚 PDF Simplification Workflow Report</h1>
        <p>Generated on: {{ report_data.generation_timestamp }}</p>
    </div>

    <div class="section">
        <h2>📊 Workflow Statistics</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{{ report_data.statistics.total_chapters }}</div>
                <div class="stat-label">Total Chapters</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ "%.1f"|format(report_data.statistics.processing_success_rate) }}%</div>
                <div class="stat-label">Processing Success</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ "%.1f"|format(report_data.statistics.quality_pass_rate) }}%</div>
                <div class="stat-label">Quality Pass Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ report_data.statistics.total_output_files }}</div>
                <div class="stat-label">Output Files</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ "%.2f"|format(report_data.statistics.average_simplification_ratio) }}</div>
                <div class="stat-label">Simplification Ratio</div>
            </div>
        </div>
    </div>

    {% if report_data.splitting %}
    <div class="section">
        <h2>✂️ PDF Splitting Results</h2>
        <p><strong>Source PDF:</strong> {{ report_data.splitting.input_file }}</p>
        <p><strong>Split Mode:</strong> {{ report_data.splitting.mode }}</p>
        <p><strong>Chapters Created:</strong> {{ report_data.splitting.output_files|length }}</p>
        <p><strong>Output Directory:</strong> {{ report_data.splitting.output_dir }}</p>

        {% if report_data.splitting.output_files %}
        <h3>Generated Chapter Files</h3>
        <div class="file-list">
            <table>
                <thead>
                    <tr><th>Chapter</th><th>Filename</th><th>Size</th></tr>
                </thead>
                <tbody>
                    {% for file in report_data.splitting.output_files %}
                    <tr>
                        <td>{{ loop.index }}</td>
                        <td>{{ file.split('/')[-1] }}</td>
                        <td>{{ "%.1f"|format(file|file_size / 1024) }} KB</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}
    </div>
    {% endif %}

    {% if report_data.processing %}
    <div class="section">
        <h2>🤖 AI Processing Results</h2>
        <p><strong>Total Chapters Processed:</strong> {{ report_data.processing|length }}</p>

        <h3>Processing Summary</h3>
        <table>
            <thead>
                <tr><th>Chapter</th><th>Status</th><th>Original Length</th><th>Simplified Length</th><th>Compression</th></tr>
            </thead>
            <tbody>
                {% for result in report_data.processing %}
                <tr>
                    <td>{{ result.source_file.split('/')[-1] }}</td>
                    <td>
                        {% if result.simplified_content %}
                            <span class="success">✅ Success</span>
                        {% else %}
                            <span class="error">❌ Failed</span>
                        {% endif %}
                    </td>
                    <td>{{ "{:,}".format(result.original_text_length or 0) }} chars</td>
                    <td>{{ "{:,}".format(result.simplified_length or 0) }} chars</td>
                    <td>
                        {% if result.original_text_length and result.original_text_length > 0 %}
                            {{ "%.1f"|format((result.simplified_length or 0) / result.original_text_length * 100) }}%
                        {% else %}
                            N/A
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% endif %}

    {% if report_data.generation %}
    <div class="section">
        <h2>📄 PDF Generation Results</h2>

        {% if report_data.generation.processing_summary %}
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{{ report_data.generation.processing_summary.individual_pdfs_generated }}</div>
                <div class="stat-label">Individual PDFs</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ report_data.generation.processing_summary.individual_docx_generated }}</div>
                <div class="stat-label">DOCX Files</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">
                    {% if report_data.generation.processing_summary.combined_pdf_generated %}✅{% else %}❌{% endif %}
                </div>
                <div class="stat-label">Combined PDF</div>
            </div>
        </div>
        {% endif %}

        <h3>Generated Files</h3>
        {% if report_data.generation.individual_pdfs %}
        <h4>Individual PDFs:</h4>
        <ul>
            {% for pdf in report_data.generation.individual_pdfs %}
            <li>{{ pdf.split('/')[-1] }}</li>
            {% endfor %}
        </ul>
        {% endif %}

        {% if report_data.generation.combined_pdf %}
        <h4>Combined PDF:</h4>
        <p>📖 {{ report_data.generation.combined_pdf.split('/')[-1] }}</p>
        {% endif %}
    </div>
    {% endif %}

    {% if report_data.validation %}
    <div class="section">
        <h2>✅ Quality Validation Results</h2>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{{ report_data.validation.files_passed }}</div>
                <div class="stat-label">Files Passed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ report_data.validation.files_failed }}</div>
                <div class="stat-label">Files Failed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ "%.1f"|format(report_data.validation.average_score) }}</div>
                <div class="stat-label">Average Score</div>
            </div>
        </div>

        {% if report_data.validation.common_issues %}
        <h3>Common Issues Found</h3>
        <table>
            <thead>
                <tr><th>Issue</th><th>Files Affected</th></tr>
            </thead>
            <tbody>
                {% for issue, count in report_data.validation.common_issues.items() %}
                <tr>
                    <td>{{ issue }}</td>
                    <td><span class="error">{{ count }}</span></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}

        <h3>File-by-File Validation</h3>
        <table>
            <thead>
                <tr><th>File</th><th>Score</th><th>Status</th><th>Issues</th></tr>
            </thead>
            <tbody>
                {% for result in report_data.validation.file_results %}
                <tr>
                    <td>{{ result.file_path.split('/')[-1] }}</td>
                    <td>{{ result.overall_score }}/100</td>
                    <td>
                        {% if result.passed %}
                            <span class="success">✅ PASSED</span>
                        {% else %}
                            <span class="error">❌ FAILED</span>
                        {% endif %}
                    </td>
                    <td>{{ result.issues|length }} issues, {{ result.warnings|length }} warnings</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% endif %}

    <div class="section">
        <h2>📋 Workflow Summary</h2>
        <div class="progress-bar">
            <div class="progress-fill" style="width: {{ report_data.statistics.processing_success_rate }}%"></div>
        </div>
        <p style="margin-top: 10px;">Overall Success Rate: {{ "%.1f"|format(report_data.statistics.processing_success_rate) }}%</p>

        <h3>Next Steps & Recommendations</h3>
        <ul>
            {% if report_data.statistics.quality_pass_rate < 80 %}
            <li class="warning">⚠️ Quality pass rate is below 80%. Review failed validations and improve AI prompts.</li>
            {% endif %}
            {% if report_data.statistics.processing_success_rate < 90 %}
            <li class="warning">⚠️ Processing success rate is below 90%. Check for API errors or content issues.</li>
            {% endif %}
            {% if report_data.validation.common_issues %}
            <li>📝 Address the most common issues: {{ report_data.validation.common_issues.keys()|list|join(', ') }}</li>
            {% endif %}
            <li class="success">✅ All generated files are available in the output directory</li>
            <li>📖 Use the combined PDF for complete study material</li>
            <li>📄 Individual chapter PDFs can be used for focused study sessions</li>
        </ul>
    </div>

    <footer style="text-align: center; margin-top: 40px; color: #666; border-top: 1px solid #ddd; padding-top: 20px;">
        <p>Generated by PDF Simplification Workflow | {{ report_data.generation_timestamp }}</p>
    </footer>
</body>
</html>
        """

        template = Template(template_str)
        return template.render(report_data=report_data)

    def generate_processing_metrics(self, processing_results: List[Dict], output_path: str = None) -> str:
        """Generate processing metrics visualization"""
        if not processing_results:
            return None

        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.logs_dir, f"processing_metrics_{timestamp}.png")

        # Prepare data
        chapter_names = []
        original_lengths = []
        simplified_lengths = []
        compression_ratios = []

        for result in processing_results:
            if "simplified_content" in result:
                chapter_names.append(os.path.basename(result["source_file"])[:20] + "...")
                original_lengths.append(result.get("original_text_length", 0))
                simplified_lengths.append(result.get("simplified_length", 0))

                if result.get("original_text_length", 0) > 0:
                    ratio = result.get("simplified_length", 0) / result["original_text_length"]
                    compression_ratios.append(ratio * 100)
                else:
                    compression_ratios.append(0)

        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

        # Chart 1: Content Length Comparison
        x = range(len(chapter_names))
        ax1.bar([i - 0.2 for i in x], original_lengths, 0.4, label='Original', alpha=0.7)
        ax1.bar([i + 0.2 for i in x], simplified_lengths, 0.4, label='Simplified', alpha=0.7)
        ax1.set_xlabel('Chapters')
        ax1.set_ylabel('Character Count')
        ax1.set_title('Content Length: Original vs Simplified')
        ax1.legend()
        ax1.tick_params(axis='x', rotation=45)

        # Chart 2: Compression Ratios
        ax2.bar(x, compression_ratios, color='green', alpha=0.7)
        ax2.set_xlabel('Chapters')
        ax2.set_ylabel('Compression Ratio (%)')
        ax2.set_title('Compression Ratios by Chapter')
        ax2.axhline(y=50, color='red', linestyle='--', label='50% Baseline')
        ax2.legend()
        ax2.tick_params(axis='x', rotation=45)

        # Chart 3: Processing Success Rate
        success_count = len([r for r in processing_results if "simplified_content" in r])
        failure_count = len(processing_results) - success_count
        ax3.pie([success_count, failure_count], labels=['Success', 'Failed'],
                autopct='%1.1f%%', colors=['green', 'red'], alpha=0.7)
        ax3.set_title('Processing Success Rate')

        # Chart 4: Content Length Distribution
        ax4.hist(simplified_lengths, bins=10, alpha=0.7, color='blue', edgecolor='black')
        ax4.set_xlabel('Simplified Content Length')
        ax4.set_ylabel('Frequency')
        ax4.set_title('Distribution of Simplified Content Lengths')

        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        self.logger.info(f"Processing metrics chart saved: {output_path}")
        return output_path

    def create_dashboard_summary(self, workflow_data: Dict) -> str:
        """Create a concise dashboard summary"""
        summary = f"""
🚀 PDF SIMPLIFICATION WORKFLOW - DASHBOARD SUMMARY
{'='*60}

📊 OVERALL STATISTICS:
• Total chapters processed: {workflow_data.get('statistics', {}).get('total_chapters', 'N/A')}
• Processing success rate: {workflow_data.get('statistics', {}).get('processing_success_rate', 0):.1f}%
• Quality pass rate: {workflow_data.get('statistics', {}).get('quality_pass_rate', 0):.1f}%
• Total output files: {workflow_data.get('statistics', {}).get('total_output_files', 'N/A')}

✂️ SPLITTING PHASE:
• Source PDF: {workflow_data.get('splitting', {}).get('input_file', 'N/A')}
• Chapters created: {len(workflow_data.get('splitting', {}).get('output_files', []))}
• Split mode: {workflow_data.get('splitting', {}).get('mode', 'N/A')}

🤖 AI PROCESSING PHASE:
• Chapters processed: {len(workflow_data.get('processing', []))}
• Average simplification ratio: {workflow_data.get('statistics', {}).get('average_simplification_ratio', 0):.2f}
• Model used: {workflow_data.get('processing', [{}])[0].get('model_used', 'N/A') if workflow_data.get('processing') else 'N/A'}

📄 GENERATION PHASE:
• Individual PDFs: {workflow_data.get('generation', {}).get('processing_summary', {}).get('individual_pdfs_generated', 0)}
• DOCX files: {workflow_data.get('generation', {}).get('processing_summary', {}).get('individual_docx_generated', 0)}
• Combined PDF: {'✅' if workflow_data.get('generation', {}).get('processing_summary', {}).get('combined_pdf_generated') else '❌'}

✅ QUALITY VALIDATION:
• Files passed: {workflow_data.get('validation', {}).get('files_passed', 0)}
• Files failed: {workflow_data.get('validation', {}).get('files_failed', 0)}
• Average score: {workflow_data.get('validation', {}).get('average_score', 0):.1f}/100

📁 OUTPUT DIRECTORY STRUCTURE:
{OUTPUT_DIR}/
├── split/          # Chapter PDFs from splitting
├── ai/             # Markdown files from AI processing
├── final/          # Final PDFs and DOCX files
└── logs/           # Reports and logs

🎯 KEY DELIVERABLES:
"""

        # Add key files
        if workflow_data.get('generation', {}).get('combined_pdf'):
            summary += f"📖 Complete Study Notes: {os.path.basename(workflow_data['generation']['combined_pdf'])}\n"

        if workflow_data.get('generation', {}).get('individual_pdfs'):
            summary += f"📄 Individual chapters: {len(workflow_data['generation']['individual_pdfs'])} PDF files\n"

        # Add recommendations
        summary += f"""
💡 RECOMMENDATIONS:
"""

        quality_rate = workflow_data.get('statistics', {}).get('quality_pass_rate', 0)
        processing_rate = workflow_data.get('statistics', {}).get('processing_success_rate', 0)

        if quality_rate < 80:
            summary += "⚠️  Quality pass rate below 80% - review failed validations\n"
        if processing_rate < 90:
            summary += "⚠️  Processing success rate below 90% - check for API issues\n"

        if quality_rate >= 80 and processing_rate >= 90:
            summary += "✅ Workflow completed successfully with high quality\n"

        summary += f"""
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        return summary

    def save_workflow_log(self, workflow_data: Dict, log_file: str = None) -> str:
        """Save complete workflow data as JSON log"""
        if log_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = os.path.join(self.logs_dir, f"workflow_log_{timestamp}.json")

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(workflow_data, f, indent=2, default=str)

        self.logger.info(f"Workflow log saved: {log_file}")
        return log_file


def generate_complete_report(splitting_results=None, processing_results=None,
                           generation_results=None, validation_results=None,
                           output_dir: str = LOGS_DIR) -> Dict[str, str]:
    """
    Generate complete workflow report with all components

    Returns:
        Dictionary with paths to generated report files
    """
    reporter = WorkflowReporter(output_dir)

    # Create HTML report
    html_report = reporter.create_workflow_report(
        splitting_results, processing_results,
        generation_results, validation_results
    )

    # Generate metrics chart
    metrics_chart = None
    if processing_results:
        metrics_chart = reporter.generate_processing_metrics(processing_results)

    # Create dashboard summary
    workflow_data = {
        'splitting': splitting_results,
        'processing': processing_results,
        'generation': generation_results,
        'validation': validation_results,
        'statistics': reporter._calculate_statistics(
            splitting_results, processing_results,
            generation_results, validation_results
        )
    }

    dashboard_summary = reporter.create_dashboard_summary(workflow_data)

    # Save dashboard summary
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dashboard_file = os.path.join(output_dir, f"dashboard_summary_{timestamp}.txt")
    with open(dashboard_file, 'w', encoding='utf-8') as f:
        f.write(dashboard_summary)

    # Save complete log
    log_file = reporter.save_workflow_log(workflow_data)

    return {
        'html_report': html_report,
        'metrics_chart': metrics_chart,
        'dashboard_summary': dashboard_file,
        'workflow_log': log_file
    }