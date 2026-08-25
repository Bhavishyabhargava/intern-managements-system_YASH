import React, { useState } from 'react';
import { Mail, Sparkles, Copy, Check, RefreshCw, Send, Edit3, Eye } from 'lucide-react';
import { Modal } from './Modal';
import { FormField } from './FormField';
import { Input } from '../atoms/Input';
import { Select } from '../atoms/Select';
import { Button } from '../atoms/Button';
import { Alert } from './Alert';
import { aiService } from '../../services/aiService';

export const AIEmailComposer = ({ isOpen, onClose, initialData = {} }) => {
  const [formData, setFormData] = useState({
    recipient_name: initialData.recipient_name || '',
    recipient_role: initialData.recipient_role || 'INTERN',
    email_purpose: 'STATUS_UPDATE',
    context_notes: '',
    project_or_task_name: initialData.project_or_task_name || '',
  });
  const [loading, setLoading] = useState(false);
  const [generatedDraft, setGeneratedDraft] = useState(null);
  const [editableText, setEditableText] = useState('');
  const [editableSubject, setEditableSubject] = useState('');
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');
  const [viewMode, setViewMode] = useState('rich'); // 'rich' | 'edit'

  const handleGenerate = async (e) => {
    e?.preventDefault();
    if (!formData.recipient_name) return;
    setLoading(true);
    setError('');
    try {
      const res = await aiService.composeEmail(formData);
      if (res.data) {
        setGeneratedDraft(res.data);
        setEditableSubject(res.data.subject_line);
        setEditableText(res.data.body_plain_text);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to generate email draft');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    const fullText = `Subject: ${editableSubject}\n\n${editableText}`;
    navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={() => {
        onClose();
        setGeneratedDraft(null);
      }}
      title="AI Enterprise Smart Email Composer"
    >
      <div className="flex flex-col gap-4">
        {error && <Alert type="error" message={error} />}

        {!generatedDraft ? (
          <form onSubmit={handleGenerate} className="flex flex-col gap-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <FormField label="Recipient Name" required>
                <Input
                  value={formData.recipient_name}
                  onChange={(e) => setFormData({ ...formData, recipient_name: e.target.value })}
                  placeholder="e.g. Rahul Sharma"
                  required
                />
              </FormField>

              <FormField label="Email Type / Category" required>
                <Select
                  value={formData.email_purpose}
                  onChange={(e) => setFormData({ ...formData, email_purpose: e.target.value })}
                  options={[
                    { label: 'Sprint Status & Deliverables Review', value: 'STATUS_UPDATE' },
                    { label: 'Official Onboarding Welcome & Itinerary', value: 'ONBOARDING_WELCOME' },
                    { label: 'Excellence & Performance Recognition', value: 'APPRECIATION' },
                    { label: 'Technical Task Assignment & Acceptance Criteria', value: 'TASK_ASSIGNMENT' },
                    { label: 'Formal Performance & Attendance Notice', value: 'WARNING_NOTICE' },
                  ]}
                />
              </FormField>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <FormField label="Project / Sprint Stream">
                <Input
                  value={formData.project_or_task_name}
                  onChange={(e) => setFormData({ ...formData, project_or_task_name: e.target.value })}
                  placeholder="e.g. IMS Full Stack SaaS Platform"
                />
              </FormField>

              <FormField label="Recipient Role">
                <Select
                  value={formData.recipient_role}
                  onChange={(e) => setFormData({ ...formData, recipient_role: e.target.value })}
                  options={[
                    { label: 'Software Engineering Intern', value: 'INTERN' },
                    { label: 'Team Lead / Supervising Manager', value: 'MANAGER' },
                    { label: 'Department Head / Admin', value: 'ADMIN' },
                  ]}
                />
              </FormField>
            </div>

            <FormField label="Specific Context / Deliverables / Instructions">
              <textarea
                value={formData.context_notes}
                onChange={(e) => setFormData({ ...formData, context_notes: e.target.value })}
                placeholder="Include specific milestone details, review expectations, deadlines, or remarks to incorporate into the corporate draft..."
                className="w-full px-3.5 py-2.5 text-xs border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary resize-none h-24"
              />
            </FormField>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-gray-100">
              <Button variant="secondary" onClick={onClose} type="button">
                Cancel
              </Button>
              <Button
                type="submit"
                variant="primary"
                disabled={loading || !formData.recipient_name}
                className="gap-2 shadow-md shadow-primary/20"
              >
                <Sparkles className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                {loading ? 'Drafting Corporate Email...' : 'Generate Professional Email'}
              </Button>
            </div>
          </form>
        ) : (
          <div className="flex flex-col gap-3 text-xs">
            {/* View Mode Toggle & Header */}
            <div className="flex items-center justify-between bg-blue-50/70 p-3 rounded-xl border border-blue-200">
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">
                  Corporate Draft Ready • {formData.email_purpose.replace('_', ' ')}
                </span>
                <input
                  type="text"
                  value={editableSubject}
                  onChange={(e) => setEditableSubject(e.target.value)}
                  className="font-bold text-gray-900 text-sm bg-transparent border-none focus:outline-none focus:ring-1 focus:ring-primary rounded px-1"
                />
              </div>

              <div className="flex items-center gap-1.5 bg-white p-1 rounded-lg border border-gray-200 shadow-2xs">
                <button
                  type="button"
                  onClick={() => setViewMode('rich')}
                  className={`px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1 transition-all ${
                    viewMode === 'rich' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Eye className="w-3.5 h-3.5" /> Formatted View
                </button>
                <button
                  type="button"
                  onClick={() => setViewMode('edit')}
                  className={`px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1 transition-all ${
                    viewMode === 'edit' ? 'bg-primary text-white' : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Edit3 className="w-3.5 h-3.5" /> Plain Text Edit
                </button>
              </div>
            </div>

            {/* Email Body Container */}
            {viewMode === 'rich' ? (
              <div className="p-4 bg-white border border-gray-200 rounded-xl max-h-72 overflow-y-auto shadow-inner text-gray-800 leading-relaxed">
                <div
                  className="prose prose-xs max-w-none"
                  dangerouslySetInnerHTML={{ __html: generatedDraft.body_html }}
                />
              </div>
            ) : (
              <textarea
                value={editableText}
                onChange={(e) => setEditableText(e.target.value)}
                rows={12}
                className="w-full p-4 bg-gray-50 border border-gray-300 rounded-xl text-xs font-mono focus:ring-2 focus:ring-primary/20 focus:border-primary focus:outline-none resize-none leading-relaxed"
              />
            )}

            {/* Footer Actions */}
            <div className="flex items-center justify-between pt-3 border-t border-gray-100">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => setGeneratedDraft(null)}
              >
                ← Back to Edit Details
              </Button>

              <div className="flex items-center gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={handleGenerate}
                  disabled={loading}
                  className="gap-1.5"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
                  Regenerate
                </Button>

                <Button
                  variant="primary"
                  size="sm"
                  onClick={handleCopy}
                  className="gap-1.5 shadow-md shadow-primary/20"
                >
                  {copied ? <Check className="w-3.5 h-3.5 text-emerald-300" /> : <Copy className="w-3.5 h-3.5" />}
                  {copied ? 'Copied Full Email!' : 'Copy to Clipboard'}
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
};
