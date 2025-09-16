import axios from 'axios';
import toast from 'react-hot-toast';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:5000/api',
  timeout: 300000, // 5 minutes for large file processing
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add loading toast for non-GET requests
    if (config.method !== 'get') {
      config.toastId = toast.loading('Processing request...');
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    // Dismiss loading toast
    if (response.config.toastId) {
      toast.dismiss(response.config.toastId);
    }
    return response;
  },
  (error) => {
    // Dismiss loading toast
    if (error.config?.toastId) {
      toast.dismiss(error.config.toastId);
    }

    // Handle different error types
    const message = error.response?.data?.message || error.message || 'An unexpected error occurred';

    if (error.code === 'ECONNABORTED') {
      toast.error('Request timeout. Please try again with a smaller file.');
    } else if (error.response?.status >= 500) {
      toast.error('Server error. Please try again later.');
    } else if (error.response?.status === 404) {
      toast.error('Service not found. Please check if the backend is running.');
    } else {
      toast.error(message);
    }

    return Promise.reject(error);
  }
);

// API endpoints
export const uploadFile = async (file, onProgress = () => {}) => {
  const formData = new FormData();
  formData.append('file', file);

  return api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      const percentCompleted = Math.round(
        (progressEvent.loaded * 100) / progressEvent.total
      );
      onProgress(percentCompleted);
    },
  });
};

export const splitPDF = async (fileId, options = {}) => {
  return api.post(`/split/${fileId}`, {
    mode: options.mode || 'fixed_range',
    fixed_range: options.fixedRange || 20,
    ranges: options.ranges,
    remove_pages: options.removePages,
    merge_after: options.mergeAfter || false,
  });
};

export const processChapters = async (splitId, options = {}) => {
  return api.post(`/process/${splitId}`, {
    model: options.model || 'claude-3-sonnet-20241022',
    custom_prompt: options.customPrompt,
  });
};

export const generateOutputs = async (processId, options = {}) => {
  return api.post(`/generate/${processId}`, {
    include_docx: options.includeDocx !== false,
    include_individual_pdfs: options.includeIndividualPdfs !== false,
    include_combined_pdf: options.includeCombinedPdf !== false,
  });
};

export const validateQuality = async (processId) => {
  return api.post(`/validate/${processId}`);
};

export const getJobStatus = async (jobId) => {
  return api.get(`/status/${jobId}`);
};

export const getResults = async (jobId) => {
  return api.get(`/results/${jobId}`);
};

export const downloadFile = async (fileId, filename) => {
  return api.get(`/download/${fileId}`, {
    responseType: 'blob',
  }).then(response => {
    // Create blob link to download
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);

    toast.success(`Downloaded ${filename}`);
  });
};

export const getWorkflowHistory = async () => {
  return api.get('/history');
};

export const deleteWorkflow = async (workflowId) => {
  return api.delete(`/workflow/${workflowId}`);
};

// WebSocket connection for real-time updates
export class WorkflowWebSocket {
  constructor(jobId, onUpdate = () => {}, onComplete = () => {}, onError = () => {}) {
    this.jobId = jobId;
    this.onUpdate = onUpdate;
    this.onComplete = onComplete;
    this.onError = onError;
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect() {
    const wsUrl = `${process.env.REACT_APP_WS_URL || 'ws://localhost:5000'}/ws/${this.jobId}`;

    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.reconnectAttempts = 0;
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);

          if (data.type === 'progress') {
            this.onUpdate(data);
          } else if (data.type === 'complete') {
            this.onComplete(data);
          } else if (data.type === 'error') {
            this.onError(data);
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        this.onError({ type: 'error', message: 'Connection error' });
      };

      this.ws.onclose = () => {
        console.log('WebSocket disconnected');

        // Attempt to reconnect
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
          setTimeout(() => {
            this.reconnectAttempts++;
            this.connect();
          }, 2000 * this.reconnectAttempts);
        }
      };

    } catch (error) {
      console.error('Error creating WebSocket:', error);
      this.onError({ type: 'error', message: 'Failed to establish connection' });
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}

export default api;