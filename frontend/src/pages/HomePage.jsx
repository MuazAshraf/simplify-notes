import React, { useState, useCallback } from 'react';
import { Brain, Zap, Download, Shield, BookOpen, ChevronRight, Play } from 'lucide-react';
import FileUpload from '../components/FileUpload';
import SplitOptions from '../components/SplitOptions';
import WorkflowProgress from '../components/WorkflowProgress';
import ResultsPanel from '../components/ResultsPanel';
import { uploadFile } from '../utils/api';
import toast from 'react-hot-toast';
import Swal from 'sweetalert2';

const HomePage = () => {
  const [currentStep, setCurrentStep] = useState(0);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [splitOptions, setSplitOptions] = useState({
    mode: 'fixed_range',
    fixedRange: 20
  });
  const [workflowJob, setWorkflowJob] = useState(null);
  const [isStarting, setIsStarting] = useState(false);

  const steps = [
    { id: 'upload', title: 'Upload PDF', icon: <BookOpen className="w-5 h-5" /> },
    { id: 'configure', title: 'Configure', icon: <Shield className="w-5 h-5" /> },
    { id: 'process', title: 'Process', icon: <Brain className="w-5 h-5" /> },
    { id: 'results', title: 'Download', icon: <Download className="w-5 h-5" /> }
  ];

  const features = [
    {
      icon: <Zap className="w-8 h-8" />,
      title: 'Smart PDF Splitting',
      description: 'Automatically splits PDFs by chapters, pages, or custom ranges'
    },
    {
      icon: <Brain className="w-8 h-8" />,
      title: 'AI Simplification',
      description: 'Converts complex content to 8th-grade reading level with AI'
    },
    {
      icon: <Download className="w-8 h-8" />,
      title: 'Multiple Formats',
      description: 'Generates PDFs, DOCX, and combined study guides'
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: 'Quality Validation',
      description: 'Automatic quality checks ensure perfect study materials'
    }
  ];

  const handleFileSelect = useCallback(async (file, onProgress) => {
    try {
      const response = await uploadFile(file, onProgress);
      setUploadedFile({
        id: response.data.file_id,
        name: file.name,
        size: file.size,
        path: response.data.file_path
      });
      setCurrentStep(1);
      toast.success('File uploaded successfully!');
    } catch (error) {
      toast.error('Failed to upload file');
      throw error;
    }
  }, []);

  const handleSplitOptionsChange = useCallback((options) => {
    setSplitOptions(options);
  }, []);

  const startWorkflow = async () => {
    if (!uploadedFile) {
      toast.error('Please upload a file first');
      return;
    }

    // Show confirmation dialog
    const result = await Swal.fire({
      title: 'Start PDF Simplification?',
      html: `
        <div style="text-align: left; margin: 20px 0;">
          <p><strong>File:</strong> ${uploadedFile.name}</p>
          <p><strong>Split Mode:</strong> ${splitOptions.mode}</p>
          <p><strong>Processing:</strong> AI-powered simplification</p>
        </div>
        <p style="color: #666; font-size: 14px;">This process may take several minutes depending on file size.</p>
      `,
      icon: 'question',
      showCancelButton: true,
      confirmButtonText: 'Start Processing',
      confirmButtonColor: '#3b82f6',
      cancelButtonText: 'Cancel'
    });

    if (!result.isConfirmed) return;

    setIsStarting(true);

    try {
      const response = await fetch('/api/start-workflow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          file_id: uploadedFile.id,
          options: {
            ...splitOptions,
            model: 'claude-3-sonnet-20241022'
          }
        })
      });

      if (!response.ok) throw new Error('Failed to start workflow');

      const data = await response.json();
      setWorkflowJob(data);
      setCurrentStep(2);
      toast.success('Workflow started successfully!');

    } catch (error) {
      toast.error('Failed to start workflow');
      console.error('Workflow start error:', error);
    } finally {
      setIsStarting(false);
    }
  };

  const handleWorkflowComplete = (data) => {
    setCurrentStep(3);
    toast.success('Workflow completed successfully!');

    Swal.fire({
      title: 'Processing Complete!',
      text: 'Your simplified PDFs are ready for download.',
      icon: 'success',
      confirmButtonText: 'View Results',
      confirmButtonColor: '#10b981'
    });
  };

  const handleWorkflowError = (data) => {
    toast.error('Workflow failed');

    Swal.fire({
      title: 'Processing Failed',
      text: data.message || 'An error occurred during processing.',
      icon: 'error',
      confirmButtonText: 'Try Again',
      confirmButtonColor: '#ef4444'
    });
  };

  const resetWorkflow = () => {
    setCurrentStep(0);
    setUploadedFile(null);
    setWorkflowJob(null);
    setSplitOptions({
      mode: 'fixed_range',
      fixedRange: 20
    });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section */}
      <div className="gradient-bg text-white py-20">
        <div className="container mx-auto px-4">
          <div className="max-w-4xl mx-auto text-center">
            <h1 className="text-5xl md:text-6xl font-bold mb-6 animate-fade-in">
              Simplify Any PDF
              <span className="block gradient-text text-transparent bg-clip-text bg-gradient-to-r from-blue-200 to-purple-200">
                Into Study Notes
              </span>
            </h1>
            <p className="text-xl md:text-2xl text-blue-100 mb-8 max-w-3xl mx-auto animate-slide-in">
              Transform complex academic PDFs into clear, memorable study materials using AI-powered simplification
            </p>

            {/* Features Preview */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-12">
              {features.map((feature, index) => (
                <div key={index} className="glass-morphism p-6 rounded-xl text-center animate-fade-in"
                     style={{ animationDelay: `${index * 0.1}s` }}>
                  <div className="text-blue-200 mb-3 flex justify-center">{feature.icon}</div>
                  <h3 className="font-semibold text-white mb-2">{feature.title}</h3>
                  <p className="text-sm text-blue-100">{feature.description}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="bg-white py-8 border-b border-gray-200">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-center space-x-4 md:space-x-8">
            {steps.map((step, index) => (
              <div key={step.id} className="flex items-center">
                <div className={`flex items-center space-x-3 px-4 py-2 rounded-lg transition-all duration-300 ${
                  currentStep === index
                    ? 'bg-primary-100 text-primary-700 shadow-soft'
                    : currentStep > index
                    ? 'bg-success-100 text-success-700'
                    : 'bg-gray-100 text-gray-500'
                }`}>
                  <div className={`p-2 rounded-full ${
                    currentStep === index
                      ? 'bg-primary-200'
                      : currentStep > index
                      ? 'bg-success-200'
                      : 'bg-gray-200'
                  }`}>
                    {step.icon}
                  </div>
                  <span className="font-medium hidden md:block">{step.title}</span>
                </div>

                {index < steps.length - 1 && (
                  <ChevronRight className={`w-5 h-5 mx-2 ${
                    currentStep > index ? 'text-success-500' : 'text-gray-300'
                  }`} />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">

          {/* Step 0: File Upload */}
          {currentStep === 0 && (
            <div className="animate-fade-in">
              <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-gray-900 mb-4">Upload Your PDF</h2>
                <p className="text-lg text-gray-600">
                  Upload your textbook, research paper, or any PDF document to get started
                </p>
              </div>

              <FileUpload
                onFileSelect={handleFileSelect}
                maxSize={100 * 1024 * 1024} // 100MB
              />
            </div>
          )}

          {/* Step 1: Configuration */}
          {currentStep === 1 && (
            <div className="animate-slide-in space-y-8">
              <div className="text-center">
                <h2 className="text-3xl font-bold text-gray-900 mb-4">Configure Processing</h2>
                <p className="text-lg text-gray-600">
                  Choose how to split your PDF and customize the processing options
                </p>
              </div>

              <SplitOptions
                onOptionsChange={handleSplitOptionsChange}
              />

              <div className="flex justify-between items-center pt-8">
                <button
                  onClick={() => setCurrentStep(0)}
                  className="btn-secondary"
                >
                  ← Back to Upload
                </button>

                <button
                  onClick={startWorkflow}
                  disabled={isStarting}
                  className="btn-primary flex items-center space-x-2"
                >
                  {isStarting ? (
                    <>
                      <div className="spinner w-4 h-4" />
                      <span>Starting...</span>
                    </>
                  ) : (
                    <>
                      <Play className="w-4 h-4" />
                      <span>Start Processing</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          )}

          {/* Step 2: Processing */}
          {currentStep === 2 && workflowJob && (
            <div className="animate-slide-in">
              <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-gray-900 mb-4">Processing Your PDF</h2>
                <p className="text-lg text-gray-600">
                  Sit back while we transform your PDF into simplified study materials
                </p>
              </div>

              <WorkflowProgress
                jobId={workflowJob.job_id}
                onComplete={handleWorkflowComplete}
                onError={handleWorkflowError}
              />

              <div className="mt-8 text-center">
                <button
                  onClick={resetWorkflow}
                  className="btn-secondary"
                >
                  Start New Workflow
                </button>
              </div>
            </div>
          )}

          {/* Step 3: Results */}
          {currentStep === 3 && workflowJob && (
            <div className="animate-fade-in">
              <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-gray-900 mb-4">Your Results Are Ready!</h2>
                <p className="text-lg text-gray-600">
                  Download your simplified study materials and review the processing analytics
                </p>
              </div>

              <ResultsPanel
                jobId={workflowJob.job_id}
                jobData={workflowJob}
              />

              <div className="mt-8 text-center">
                <button
                  onClick={resetWorkflow}
                  className="btn-primary"
                >
                  Process Another PDF
                </button>
              </div>
            </div>
          )}

        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-300 py-12 mt-20">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <h3 className="text-2xl font-bold text-white mb-4">PDF Simplification Workflow</h3>
            <p className="text-gray-400 max-w-2xl mx-auto">
              Transform complex academic content into clear, memorable study materials
              with AI-powered simplification and quality validation.
            </p>
            <div className="mt-8 flex justify-center space-x-4">
              <span className="px-3 py-1 bg-gray-800 rounded-full text-sm">AI-Powered</span>
              <span className="px-3 py-1 bg-gray-800 rounded-full text-sm">Quality Assured</span>
              <span className="px-3 py-1 bg-gray-800 rounded-full text-sm">Multiple Formats</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default HomePage;