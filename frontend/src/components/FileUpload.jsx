import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File, X, CheckCircle, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

const FileUpload = ({ onFileSelect, maxSize = 50 * 1024 * 1024 }) => { // 50MB default
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);

  const onDrop = useCallback(async (acceptedFiles, rejectedFiles) => {
    // Handle rejected files
    rejectedFiles.forEach((file) => {
      file.errors.forEach((error) => {
        if (error.code === 'file-too-large') {
          toast.error(`File is too large. Maximum size is ${maxSize / 1024 / 1024}MB`);
        } else if (error.code === 'file-invalid-type') {
          toast.error('Only PDF files are allowed');
        } else {
          toast.error(error.message);
        }
      });
    });

    // Handle accepted files
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      setUploadedFile({
        name: file.name,
        size: file.size,
        type: file.type,
        file: file
      });

      setIsUploading(true);
      setUploadProgress(0);

      try {
        // Simulate upload progress for demo
        const progressInterval = setInterval(() => {
          setUploadProgress(prev => {
            if (prev >= 90) {
              clearInterval(progressInterval);
              return prev;
            }
            return prev + Math.random() * 20;
          });
        }, 200);

        // Call parent callback with file
        await onFileSelect(file, (progress) => {
          setUploadProgress(progress);
        });

        clearInterval(progressInterval);
        setUploadProgress(100);
        toast.success('File uploaded successfully!');
      } catch (error) {
        toast.error('Upload failed. Please try again.');
        setUploadedFile(null);
      } finally {
        setIsUploading(false);
      }
    }
  }, [onFileSelect, maxSize]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxSize: maxSize,
    maxFiles: 1,
    multiple: false
  });

  const removeFile = () => {
    setUploadedFile(null);
    setUploadProgress(0);
    setIsUploading(false);
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="w-full">
      {!uploadedFile && (
        <div
          {...getRootProps()}
          className={`upload-area cursor-pointer ${
            isDragActive ? 'drag-active' : 'hover:border-primary-400 hover:bg-gray-50'
          }`}
        >
          <input {...getInputProps()} />

          <div className="flex flex-col items-center space-y-4">
            <div className={`p-4 rounded-full ${
              isDragActive ? 'bg-primary-100' : 'bg-gray-100'
            } animate-float`}>
              <Upload className={`w-8 h-8 ${
                isDragActive ? 'text-primary-600' : 'text-gray-600'
              }`} />
            </div>

            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                {isDragActive ? 'Drop your PDF here' : 'Upload PDF Document'}
              </h3>
              <p className="text-gray-600 mb-4">
                Drag and drop your PDF file here, or click to browse
              </p>

              <div className="flex items-center justify-center space-x-4 text-sm text-gray-500">
                <span className="flex items-center">
                  <File className="w-4 h-4 mr-1" />
                  PDF only
                </span>
                <span>•</span>
                <span>Max {maxSize / 1024 / 1024}MB</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {uploadedFile && (
        <div className="card animate-slide-in">
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-primary-100 rounded-lg">
                <File className="w-5 h-5 text-primary-600" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">{uploadedFile.name}</h4>
                <p className="text-sm text-gray-600">{formatFileSize(uploadedFile.size)}</p>
              </div>
            </div>

            <div className="flex items-center space-x-2">
              {uploadProgress === 100 && !isUploading && (
                <CheckCircle className="w-5 h-5 text-success-600" />
              )}
              {isUploading && uploadProgress < 100 && (
                <div className="spinner" />
              )}
              <button
                onClick={removeFile}
                className="p-1 hover:bg-gray-100 rounded-full transition-colors"
                disabled={isUploading}
              >
                <X className="w-4 h-4 text-gray-400" />
              </button>
            </div>
          </div>

          {isUploading && (
            <div className="mb-4">
              <div className="flex justify-between text-sm text-gray-600 mb-2">
                <span>Uploading...</span>
                <span>{Math.round(uploadProgress)}%</span>
              </div>
              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            </div>
          )}

          {uploadProgress === 100 && !isUploading && (
            <div className="bg-success-50 border border-success-200 rounded-lg p-3 animate-fade-in">
              <div className="flex items-center">
                <CheckCircle className="w-4 h-4 text-success-600 mr-2" />
                <span className="text-sm font-medium text-success-800">
                  Upload completed successfully!
                </span>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default FileUpload;