import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, Sparkles, AlertCircle, Target, CheckCircle2 } from 'lucide-react';
import { Modal } from './Modal';
import { FormField } from './FormField';
import { Select } from '../atoms/Select';
import { Button } from '../atoms/Button';
import { aiService } from '../../services/aiService';

export const ResumeSkillGapUploader = ({ isOpen, onClose, onAnalysisComplete }) => {
  const [targetRole, setTargetRole] = useState('Full Stack Engineer (React & Python)');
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

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setError('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('target_role', targetRole);

      const res = await aiService.analyzeSkillGapFromResume(formData);
      if (res.data) {
        onAnalysisComplete(res.data);
        onClose();
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to analyze resume. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Upload Resume for AI Skill Gap Analysis"
    >
      <form onSubmit={handleAnalyze} className="flex flex-col gap-4">
        {error && (
          <div className="flex items-center gap-2 text-danger text-xs p-2.5 bg-red-50 rounded-lg border border-red-200">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <FormField label="Target Engineering Career Path" required>
          <Select
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value)}
            options={[
              { label: 'Full Stack Engineer (React & Python)', value: 'Full Stack Engineer (React & Python)' },
              { label: 'Backend API Developer (FastAPI & PostgreSQL)', value: 'Backend API Developer (FastAPI & PostgreSQL)' },
              { label: 'Frontend UI Specialist (React & TailwindCSS)', value: 'Frontend UI Specialist (React & TailwindCSS)' },
              { label: 'Cloud & DevOps Engineer (Docker & Linux)', value: 'Cloud & DevOps Engineer (Docker & Linux)' },
              { label: 'AI & Data Science Trainee', value: 'AI & Data Science Trainee' },
            ]}
          />
        </FormField>

        {/* Drag & Drop Area */}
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
                <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB • Ready for AI extraction</p>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-2">
              <div className="p-3 bg-blue-50 text-primary rounded-full">
                <UploadCloud className="w-6 h-6" />
              </div>
              <div>
                <span className="font-semibold text-primary text-sm">Click to upload your resume</span>
                <span className="text-gray-500 text-sm"> or drag and drop</span>
              </div>
              <p className="text-xs text-gray-400">PDF, JPG, or PNG (Max 10MB)</p>
            </div>
          )}
        </div>

        <div className="flex items-center justify-end gap-2 pt-2 border-t border-gray-100">
          <Button variant="secondary" onClick={onClose} type="button">
            Cancel
          </Button>
          <Button
            type="submit"
            variant="primary"
            disabled={!file || loading}
            className="gap-2 shadow-md shadow-primary/20"
          >
            <Sparkles className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            {loading ? 'AI Extracting & Comparing Skills...' : 'Analyze My Skill Gaps'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};
