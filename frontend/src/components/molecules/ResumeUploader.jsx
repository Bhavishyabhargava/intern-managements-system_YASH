import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, Sparkles, AlertCircle } from 'lucide-react';
import { aiService } from '../../services/aiService';
import { Button } from '../atoms/Button';

export const ResumeUploader = ({ onAnalysisComplete }) => {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const inputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (uploadedFile) => {
    setError('');
    const validTypes = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
    if (!validTypes.includes(uploadedFile.type)) {
      setError('Please upload a valid PDF, JPG, or PNG resume file.');
      return;
    }
    if (uploadedFile.size > 10 * 1024 * 1024) {
      setError('File size exceeds the 10MB limit.');
      return;
    }
    setFile(uploadedFile);
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await aiService.analyzeResume(formData);
      if (res.data) {
        onAnalysisComplete(res.data);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to analyze resume with AI. Please check the file.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-3">
      <div
        className={`border-2 border-dashed rounded-xl p-6 flex flex-col items-center justify-center text-center cursor-pointer transition-all duration-200 ${
          dragActive
            ? 'border-primary bg-blue-50/50 scale-[0.99]'
            : 'border-gray-300 hover:border-primary hover:bg-gray-50/50'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          className="hidden"
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={handleChange}
        />

        {file ? (
          <div className="flex items-center gap-3 text-left">
            <div className="p-3 bg-blue-100 text-primary rounded-lg">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <p className="font-semibold text-gray-900 text-sm">{file.name}</p>
              <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <div className="p-3 bg-blue-50 text-primary rounded-full">
              <UploadCloud className="w-6 h-6" />
            </div>
            <div>
              <span className="font-semibold text-primary text-sm">Click to upload</span>
              <span className="text-gray-500 text-sm"> or drag and drop</span>
            </div>
            <p className="text-xs text-gray-400">PDF, JPG, or PNG (Max 10MB)</p>
          </div>
        )}
      </div>

      {error && (
        <div className="flex items-center gap-2 text-danger text-xs p-2 bg-red-50 rounded-lg border border-red-200">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {file && (
        <Button
          type="button"
          variant="primary"
          onClick={handleAnalyze}
          disabled={loading}
          className="w-full gap-2 justify-center py-2.5 shadow-md shadow-primary/20"
        >
          <Sparkles className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          {loading ? 'AI Extracting Resume Data...' : 'Analyze Resume with AI'}
        </Button>
      )}
    </div>
  );
};
