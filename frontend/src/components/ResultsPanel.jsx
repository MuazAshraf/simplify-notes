import React, { useState, useEffect } from 'react';
import {
  Download,
  FileText,
  BookOpen,
  BarChart3,
  CheckCircle,
  AlertTriangle,
  Eye,
  ExternalLink,
  Folder,
  Clock
} from 'lucide-react';
import { downloadFile, getJobResults } from '../utils/api';
import toast from 'react-hot-toast';

const ResultsPanel = ({ jobId, jobData }) => {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloadingFiles, setDownloadingFiles] = useState({});

  useEffect(() => {
    if (jobId && jobData?.status === 'completed') {
      fetchResults();
    }
  }, [jobId, jobData]);

  const fetchResults = async () => {
    try {
      const response = await getJobResults(jobId);
      setResults(response.data.results);
    } catch (error) {
      toast.error('Failed to fetch results');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async (fileType, filename) => {
    if (downloadingFiles[fileType]) return;

    setDownloadingFiles(prev => ({ ...prev, [fileType]: true }));

    try {
      await downloadFile(jobId, fileType);
      toast.success(`Downloaded ${filename}`);
    } catch (error) {
      toast.error(`Failed to download ${filename}`);
    } finally {
      setDownloadingFiles(prev => ({ ...prev, [fileType]: false }));
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return 'Unknown size';
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
  };

  const getStatCard = (title, value, icon, color = 'primary') => (
    <div className="card p-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600">{title}</p>
          <p className={`text-2xl font-bold text-${color}-600`}>{value}</p>
        </div>
        <div className={`p-3 bg-${color}-100 rounded-full`}>
          {icon}
        </div>
      </div>
    </div>
  );

  if (loading) {
    return (
      <div className="animate-pulse space-y-4">
        <div className="h-32 bg-gray-200 rounded-xl"></div>
        <div className="h-48 bg-gray-200 rounded-xl"></div>
        <div className="h-64 bg-gray-200 rounded-xl"></div>
      </div>
    );
  }

  if (!results) {
    return (
      <div className="card text-center py-12">
        <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Results Available</h3>
        <p className="text-gray-600">Results will appear here once the workflow completes.</p>
      </div>
    );
  }

  const { splitting, processing, generation, validation, reports } = results;

  return (
    <div className="space-y-8">
      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {getStatCard(
          'Chapters Created',
          splitting?.output_files?.length || 0,
          <FileText className="w-6 h-6" />,
          'blue'
        )}
        {getStatCard(
          'Processing Success',
          `${processing ? Math.round((processing.filter(p => p.simplified_content).length / processing.length) * 100) : 0}%`,
          <CheckCircle className="w-6 h-6" />,
          'green'
        )}
        {getStatCard(
          'Quality Score',
          `${Math.round(validation?.average_score || 0)}/100`,
          <BarChart3 className="w-6 h-6" />,
          'purple'
        )}
        {getStatCard(
          'Output Files',
          generation?.processing_summary?.individual_pdfs_generated || 0,
          <Download className="w-6 h-6" />,
          'indigo'
        )}
      </div>

      {/* Download Section */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-semibold text-gray-900">Download Results</h3>
          <div className="flex items-center text-sm text-gray-600">
            <Clock className="w-4 h-4 mr-1" />
            Completed {new Date(jobData?.updated_at).toLocaleString()}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Combined PDF */}
          {generation?.combined_pdf && (
            <div className="border border-gray-200 rounded-lg p-4 hover:shadow-soft transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-primary-100 rounded-lg">
                    <BookOpen className="w-6 h-6 text-primary-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Complete Study Guide</h4>
                    <p className="text-sm text-gray-600">All chapters combined</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {generation.combined_pdf.split('/').pop()}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDownload('combined_pdf', 'Complete_Study_Guide.pdf')}
                  disabled={downloadingFiles.combined_pdf}
                  className="btn-primary flex items-center space-x-2"
                >
                  {downloadingFiles.combined_pdf ? (
                    <div className="spinner w-4 h-4" />
                  ) : (
                    <Download className="w-4 h-4" />
                  )}
                  <span>Download</span>
                </button>
              </div>
            </div>
          )}

          {/* Individual PDFs */}
          {generation?.individual_pdfs?.length > 0 && (
            <div className="border border-gray-200 rounded-lg p-4 hover:shadow-soft transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-success-100 rounded-lg">
                    <Folder className="w-6 h-6 text-success-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Individual Chapters</h4>
                    <p className="text-sm text-gray-600">{generation.individual_pdfs.length} PDF files</p>
                    <p className="text-xs text-gray-500 mt-1">
                      Chapter-by-chapter study materials
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDownload('individual_pdfs', 'Individual_Chapters.zip')}
                  disabled={downloadingFiles.individual_pdfs}
                  className="btn-success flex items-center space-x-2"
                >
                  {downloadingFiles.individual_pdfs ? (
                    <div className="spinner w-4 h-4" />
                  ) : (
                    <Download className="w-4 h-4" />
                  )}
                  <span>Download All</span>
                </button>
              </div>
            </div>
          )}

          {/* HTML Report */}
          {reports?.html_report && (
            <div className="border border-gray-200 rounded-lg p-4 hover:shadow-soft transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-indigo-100 rounded-lg">
                    <BarChart3 className="w-6 h-6 text-indigo-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Analytics Report</h4>
                    <p className="text-sm text-gray-600">Interactive HTML dashboard</p>
                    <p className="text-xs text-gray-500 mt-1">
                      Detailed workflow analysis
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDownload('report', 'Workflow_Report.html')}
                  disabled={downloadingFiles.report}
                  className="btn-secondary flex items-center space-x-2"
                >
                  {downloadingFiles.report ? (
                    <div className="spinner w-4 h-4" />
                  ) : (
                    <Download className="w-4 h-4" />
                  )}
                  <span>Download</span>
                </button>
              </div>
            </div>
          )}

          {/* Dashboard Summary */}
          {reports?.dashboard_file && (
            <div className="border border-gray-200 rounded-lg p-4 hover:shadow-soft transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-yellow-100 rounded-lg">
                    <FileText className="w-6 h-6 text-yellow-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Dashboard Summary</h4>
                    <p className="text-sm text-gray-600">Text-based overview</p>
                    <p className="text-xs text-gray-500 mt-1">
                      Quick summary and statistics
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDownload('dashboard', 'Dashboard_Summary.txt')}
                  disabled={downloadingFiles.dashboard}
                  className="btn-secondary flex items-center space-x-2"
                >
                  {downloadingFiles.dashboard ? (
                    <div className="spinner w-4 h-4" />
                  ) : (
                    <Download className="w-4 h-4" />
                  )}
                  <span>Download</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Processing Summary */}
      {processing && (
        <div className="card">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Processing Summary</h3>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4">Chapter</th>
                  <th className="text-left py-3 px-4">Status</th>
                  <th className="text-left py-3 px-4">Original Length</th>
                  <th className="text-left py-3 px-4">Simplified Length</th>
                  <th className="text-left py-3 px-4">Compression</th>
                </tr>
              </thead>
              <tbody>
                {processing.map((result, index) => (
                  <tr key={index} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <div className="font-medium text-sm">
                        {result.source_file?.split('/').pop() || `Chapter ${index + 1}`}
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      {result.simplified_content ? (
                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-success-100 text-success-800">
                          <CheckCircle className="w-3 h-3 mr-1" />
                          Success
                        </span>
                      ) : (
                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-error-100 text-error-800">
                          <AlertTriangle className="w-3 h-3 mr-1" />
                          Failed
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">
                      {(result.original_text_length || 0).toLocaleString()} chars
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">
                      {(result.simplified_length || 0).toLocaleString()} chars
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">
                      {result.original_text_length && result.original_text_length > 0 ? (
                        <span className="font-medium">
                          {Math.round((result.simplified_length || 0) / result.original_text_length * 100)}%
                        </span>
                      ) : (
                        'N/A'
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Quality Validation */}
      {validation && (
        <div className="card">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Quality Validation</h3>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="text-center p-4 bg-success-50 rounded-lg">
              <div className="text-2xl font-bold text-success-600">{validation.files_passed || 0}</div>
              <div className="text-sm text-success-700">Files Passed</div>
            </div>
            <div className="text-center p-4 bg-error-50 rounded-lg">
              <div className="text-2xl font-bold text-error-600">{validation.files_failed || 0}</div>
              <div className="text-sm text-error-700">Files Failed</div>
            </div>
            <div className="text-center p-4 bg-primary-50 rounded-lg">
              <div className="text-2xl font-bold text-primary-600">
                {Math.round(validation.average_score || 0)}/100
              </div>
              <div className="text-sm text-primary-700">Average Score</div>
            </div>
          </div>

          {validation.common_issues && Object.keys(validation.common_issues).length > 0 && (
            <div className="mt-4">
              <h4 className="font-medium text-gray-900 mb-2">Common Issues Found:</h4>
              <ul className="space-y-1">
                {Object.entries(validation.common_issues).map(([issue, count]) => (
                  <li key={issue} className="flex justify-between items-center text-sm">
                    <span className="text-gray-700">{issue}</span>
                    <span className="bg-error-100 text-error-800 px-2 py-1 rounded-full text-xs">
                      {count} files
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ResultsPanel;