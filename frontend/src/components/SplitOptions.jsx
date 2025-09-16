import React, { useState } from 'react';
import { Scissors, Hash, Trash2, HardDrive } from 'lucide-react';
import Choices from 'choices.js';
import 'choices.js/public/assets/styles/choices.min.css';

const SplitOptions = ({ onOptionsChange, disabled = false }) => {
  const [splitMode, setSplitMode] = useState('fixed_range');
  const [fixedRange, setFixedRange] = useState(20);
  const [ranges, setRanges] = useState('');
  const [removePages, setRemovePages] = useState('');
  const [mergeAfter, setMergeAfter] = useState(false);

  const splitModes = [
    {
      id: 'fixed_range',
      title: 'Fixed Range',
      description: 'Split into equal chunks of pages',
      icon: <Hash className="w-5 h-5" />,
      color: 'primary'
    },
    {
      id: 'ranges',
      title: 'Custom Ranges',
      description: 'Define specific page ranges',
      icon: <Scissors className="w-5 h-5" />,
      color: 'success'
    },
    {
      id: 'remove_pages',
      title: 'Remove Pages',
      description: 'Remove unwanted pages',
      icon: <Trash2 className="w-5 h-5" />,
      color: 'error'
    },
    {
      id: 'filesize',
      title: 'By File Size',
      description: 'Split by maximum file size',
      icon: <HardDrive className="w-5 h-5" />,
      color: 'warning'
    }
  ];

  const handleModeChange = (mode) => {
    setSplitMode(mode);
    updateOptions({ mode });
  };

  const updateOptions = (changes) => {
    const options = {
      mode: splitMode,
      fixedRange,
      ranges,
      removePages,
      mergeAfter,
      ...changes
    };

    onOptionsChange(options);
  };

  const getColorClasses = (color, selected) => {
    const colors = {
      primary: selected ? 'border-primary-500 bg-primary-50 text-primary-700' : 'border-gray-200 hover:border-primary-300',
      success: selected ? 'border-success-500 bg-success-50 text-success-700' : 'border-gray-200 hover:border-success-300',
      error: selected ? 'border-error-500 bg-error-50 text-error-700' : 'border-gray-200 hover:border-error-300',
      warning: selected ? 'border-warning-500 bg-warning-50 text-warning-700' : 'border-gray-200 hover:border-warning-300'
    };
    return colors[color] || colors.primary;
  };

  return (
    <div className="w-full">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Choose Splitting Method
      </h3>

      {/* Split Mode Selection */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        {splitModes.map((mode) => (
          <button
            key={mode.id}
            type="button"
            disabled={disabled}
            onClick={() => handleModeChange(mode.id)}
            className={`p-4 rounded-xl border-2 transition-all duration-200 text-left ${
              getColorClasses(mode.color, splitMode === mode.id)
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:shadow-soft'}`}
          >
            <div className="flex items-start space-x-3">
              <div className={`p-2 rounded-lg ${
                splitMode === mode.id
                  ? `bg-${mode.color}-100`
                  : 'bg-gray-100'
              }`}>
                {mode.icon}
              </div>
              <div className="flex-1">
                <h4 className="font-medium mb-1">{mode.title}</h4>
                <p className="text-sm opacity-75">{mode.description}</p>
              </div>
              {splitMode === mode.id && (
                <div className="w-2 h-2 bg-current rounded-full animate-pulse" />
              )}
            </div>
          </button>
        ))}
      </div>

      {/* Mode-specific Options */}
      <div className="space-y-4">
        {splitMode === 'fixed_range' && (
          <div className="card animate-slide-in">
            <label className="form-label">Pages per Chunk</label>
            <div className="flex items-center space-x-4">
              <input
                type="range"
                min="5"
                max="50"
                value={fixedRange}
                disabled={disabled}
                onChange={(e) => {
                  setFixedRange(parseInt(e.target.value));
                  updateOptions({ fixedRange: parseInt(e.target.value) });
                }}
                className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
              />
              <div className="bg-primary-100 text-primary-700 px-3 py-1 rounded-full font-medium min-w-[60px] text-center">
                {fixedRange}
              </div>
            </div>
            <p className="text-sm text-gray-600 mt-2">
              Each chapter will contain approximately {fixedRange} pages
            </p>
          </div>
        )}

        {splitMode === 'ranges' && (
          <div className="card animate-slide-in">
            <label className="form-label">Page Ranges</label>
            <input
              type="text"
              value={ranges}
              disabled={disabled}
              onChange={(e) => {
                setRanges(e.target.value);
                updateOptions({ ranges: e.target.value });
              }}
              placeholder="e.g., 1-25,26-50,51-75"
              className="form-input"
            />
            <p className="text-sm text-gray-600 mt-2">
              Define specific page ranges separated by commas. Example: 1-25,26-50,51-75
            </p>
          </div>
        )}

        {splitMode === 'remove_pages' && (
          <div className="card animate-slide-in">
            <label className="form-label">Pages to Remove</label>
            <input
              type="text"
              value={removePages}
              disabled={disabled}
              onChange={(e) => {
                setRemovePages(e.target.value);
                updateOptions({ removePages: e.target.value });
              }}
              placeholder="e.g., 1,4,8-12,16"
              className="form-input"
            />
            <p className="text-sm text-gray-600 mt-2">
              Specify pages to remove. Use single numbers or ranges. Example: 1,4,8-12,16
            </p>
          </div>
        )}

        {splitMode === 'filesize' && (
          <div className="card animate-slide-in">
            <label className="form-label">Maximum File Size (MB)</label>
            <select
              value={fixedRange}
              disabled={disabled}
              onChange={(e) => {
                setFixedRange(parseInt(e.target.value));
                updateOptions({ fixedRange: parseInt(e.target.value) });
              }}
              className="form-input"
            >
              <option value={1}>1 MB</option>
              <option value={2}>2 MB</option>
              <option value={5}>5 MB</option>
              <option value={10}>10 MB</option>
              <option value={20}>20 MB</option>
            </select>
            <p className="text-sm text-gray-600 mt-2">
              Split PDF to ensure each file is under the specified size
            </p>
          </div>
        )}

        {/* Merge After Option */}
        {splitMode === 'ranges' && (
          <div className="card animate-slide-in">
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="checkbox"
                checked={mergeAfter}
                disabled={disabled}
                onChange={(e) => {
                  setMergeAfter(e.target.checked);
                  updateOptions({ mergeAfter: e.target.checked });
                }}
                className="w-4 h-4 text-primary-600 bg-gray-100 border-gray-300 rounded focus:ring-primary-500 focus:ring-2"
              />
              <span className="text-sm font-medium text-gray-700">
                Merge all ranges after splitting
              </span>
            </label>
            <p className="text-sm text-gray-600 mt-2 ml-7">
              Create individual files first, then combine them into a single merged PDF
            </p>
          </div>
        )}
      </div>

      {/* Preview Summary */}
      <div className="mt-6 p-4 bg-gray-50 rounded-lg">
        <h4 className="font-medium text-gray-900 mb-2">Split Configuration Summary:</h4>
        <ul className="text-sm text-gray-600 space-y-1">
          <li>• <strong>Mode:</strong> {splitModes.find(m => m.id === splitMode)?.title}</li>
          {splitMode === 'fixed_range' && (
            <li>• <strong>Chunk size:</strong> {fixedRange} pages each</li>
          )}
          {splitMode === 'ranges' && ranges && (
            <li>• <strong>Ranges:</strong> {ranges}</li>
          )}
          {splitMode === 'remove_pages' && removePages && (
            <li>• <strong>Remove pages:</strong> {removePages}</li>
          )}
          {mergeAfter && (
            <li>• <strong>Post-processing:</strong> Merge after splitting</li>
          )}
        </ul>
      </div>
    </div>
  );
};

export default SplitOptions;