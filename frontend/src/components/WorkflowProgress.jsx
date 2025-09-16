import React, { useState, useEffect } from 'react';
import { Check, Clock, AlertCircle, FileText, Brain, Download, Shield, BarChart3 } from 'lucide-react';
import io from 'socket.io-client';

const WorkflowProgress = ({ jobId, onComplete, onError }) => {
  const [jobStatus, setJobStatus] = useState(null);
  const [socket, setSocket] = useState(null);

  const phases = [
    {
      id: 'initializing',
      title: 'Initializing',
      description: 'Setting up workflow',
      icon: <Clock className="w-5 h-5" />,
      color: 'gray'
    },
    {
      id: 'splitting',
      title: 'PDF Splitting',
      description: 'Breaking PDF into chapters',
      icon: <FileText className="w-5 h-5" />,
      color: 'blue'
    },
    {
      id: 'processing',
      title: 'AI Processing',
      description: 'Simplifying content with AI',
      icon: <Brain className="w-5 h-5" />,
      color: 'purple'
    },
    {
      id: 'generating',
      title: 'PDF Generation',
      description: 'Creating final documents',
      icon: <Download className="w-5 h-5" />,
      color: 'green'
    },
    {
      id: 'validating',
      title: 'Quality Check',
      description: 'Validating output quality',
      icon: <Shield className="w-5 h-5" />,
      color: 'yellow'
    },
    {
      id: 'reporting',
      title: 'Generating Reports',
      description: 'Creating analytics dashboard',
      icon: <BarChart3 className="w-5 h-5" />,
      color: 'indigo'
    },
    {
      id: 'finished',
      title: 'Completed',
      description: 'Workflow finished successfully',
      icon: <Check className="w-5 h-5" />,
      color: 'green'
    }
  ];

  useEffect(() => {
    if (!jobId) return;

    // Initialize WebSocket connection
    const newSocket = io(process.env.REACT_APP_API_URL || 'http://localhost:5000');
    setSocket(newSocket);

    // Join job room for real-time updates
    newSocket.emit('join_job', { job_id: jobId });

    // Listen for job updates
    newSocket.on('job_update', (data) => {
      if (data.job_id === jobId) {
        setJobStatus(data);

        if (data.status === 'completed') {
          onComplete && onComplete(data);
        } else if (data.status === 'failed') {
          onError && onError(data);
        }
      }
    });

    // Cleanup on unmount
    return () => {
      newSocket.close();
    };
  }, [jobId, onComplete, onError]);

  if (!jobStatus) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded mb-4"></div>
        <div className="h-2 bg-gray-200 rounded mb-2"></div>
        <div className="h-2 bg-gray-200 rounded w-3/4"></div>
      </div>
    );
  }

  const getCurrentPhaseIndex = () => {
    return phases.findIndex(phase => phase.id === jobStatus.phase) || 0;
  };

  const getPhaseStatus = (phaseIndex) => {
    const currentIndex = getCurrentPhaseIndex();
    if (phaseIndex < currentIndex) return 'completed';
    if (phaseIndex === currentIndex) {
      if (jobStatus.status === 'failed') return 'error';
      return 'active';
    }
    return 'pending';
  };

  const getColorClasses = (color, status) => {
    const colorMap = {
      gray: {
        completed: 'bg-gray-500 text-white',
        active: 'bg-gray-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      },
      blue: {
        completed: 'bg-blue-500 text-white',
        active: 'bg-blue-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      },
      purple: {
        completed: 'bg-purple-500 text-white',
        active: 'bg-purple-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      },
      green: {
        completed: 'bg-green-500 text-white',
        active: 'bg-green-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      },
      yellow: {
        completed: 'bg-yellow-500 text-white',
        active: 'bg-yellow-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      },
      indigo: {
        completed: 'bg-indigo-500 text-white',
        active: 'bg-indigo-500 text-white animate-pulse',
        pending: 'bg-gray-100 text-gray-400',
        error: 'bg-red-500 text-white'
      }
    };

    return colorMap[color]?.[status] || colorMap.gray[status];
  };

  return (
    <div className="w-full space-y-6">
      {/* Overall Progress */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Workflow Progress</h3>
          <div className="text-sm text-gray-600">
            {jobStatus.progress}% Complete
          </div>
        </div>

        <div className="progress-bar mb-2">
          <div
            className="progress-fill"
            style={{ width: `${jobStatus.progress}%` }}
          />
        </div>

        <div className="flex items-center justify-between text-sm text-gray-600">
          <span>
            Status: <span className="font-medium">{jobStatus.status}</span>
          </span>
          <span>
            Phase: <span className="font-medium">{jobStatus.phase}</span>
          </span>
        </div>

        {jobStatus.status === 'failed' && jobStatus.errors && jobStatus.errors.length > 0 && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
            <div className="flex items-center text-red-800">
              <AlertCircle className="w-4 h-4 mr-2" />
              <span className="font-medium">Error occurred:</span>
            </div>
            <div className="mt-1 text-sm text-red-700">
              {jobStatus.errors[jobStatus.errors.length - 1].error}
            </div>
          </div>
        )}
      </div>

      {/* Phase Details */}
      <div className="card">
        <h4 className="font-medium text-gray-900 mb-4">Processing Phases</h4>

        <div className="space-y-4">
          {phases.map((phase, index) => {
            const status = getPhaseStatus(index);

            return (
              <div
                key={phase.id}
                className={`flex items-center space-x-4 p-3 rounded-lg transition-all duration-300 ${
                  status === 'active' ? 'bg-primary-50 border border-primary-200' : ''
                }`}
              >
                <div
                  className={`p-2 rounded-full transition-all duration-300 ${getColorClasses(
                    phase.color,
                    status
                  )}`}
                >
                  {status === 'completed' ? (
                    <Check className="w-5 h-5" />
                  ) : status === 'error' ? (
                    <AlertCircle className="w-5 h-5" />
                  ) : (
                    phase.icon
                  )}
                </div>

                <div className="flex-1">
                  <h5 className={`font-medium ${
                    status === 'active' ? 'text-primary-900' :
                    status === 'completed' ? 'text-gray-900' :
                    status === 'error' ? 'text-red-900' :
                    'text-gray-500'
                  }`}>
                    {phase.title}
                  </h5>
                  <p className={`text-sm ${
                    status === 'active' ? 'text-primary-700' :
                    status === 'completed' ? 'text-gray-600' :
                    status === 'error' ? 'text-red-600' :
                    'text-gray-400'
                  }`}>
                    {phase.description}
                  </p>
                </div>

                {status === 'active' && (
                  <div className="flex items-center space-x-2">
                    <div className="spinner w-4 h-4" />
                    <span className="text-sm text-primary-600 font-medium">Processing...</span>
                  </div>
                )}

                {status === 'completed' && (
                  <div className="flex items-center space-x-1">
                    <Check className="w-4 h-4 text-green-600" />
                    <span className="text-sm text-green-600 font-medium">Done</span>
                  </div>
                )}

                {status === 'error' && (
                  <div className="flex items-center space-x-1">
                    <AlertCircle className="w-4 h-4 text-red-600" />
                    <span className="text-sm text-red-600 font-medium">Failed</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Time Information */}
      <div className="card">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <h5 className="text-sm font-medium text-gray-700 mb-1">Started</h5>
            <p className="text-sm text-gray-600">
              {new Date(jobStatus.created_at).toLocaleString()}
            </p>
          </div>
          <div>
            <h5 className="text-sm font-medium text-gray-700 mb-1">Last Updated</h5>
            <p className="text-sm text-gray-600">
              {new Date(jobStatus.updated_at).toLocaleString()}
            </p>
          </div>
        </div>

        {jobStatus.status === 'completed' && (
          <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-center text-green-800">
              <Check className="w-4 h-4 mr-2" />
              <span className="font-medium">Workflow completed successfully!</span>
            </div>
            <p className="mt-1 text-sm text-green-700">
              Your simplified PDFs are ready for download.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default WorkflowProgress;