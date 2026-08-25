import React, { useEffect, useState, useRef } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { FormField } from '../../components/molecules/FormField';
import { Input } from '../../components/atoms/Input';
import { Alert } from '../../components/molecules/Alert';
import { Modal } from '../../components/molecules/Modal';
import { submissionService } from '../../services/submissionService';
import {
  UploadCloud,
  FileArchive,
  CheckCircle2,
  Clock,
  AlertCircle,
  ExternalLink,
  Github,
  Download,
  MessageSquare,
  Sparkles,
  Plus,
  RefreshCw,
} from 'lucide-react';

export const InternSubmissionsPage = () => {
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [selectedSubmission, setSelectedSubmission] = useState(null);
  const [alertMsg, setAlertMsg] = useState(null);

  // Form State
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [githubUrl, setGithubUrl] = useState('');
  const [liveDemoUrl, setLiveDemoUrl] = useState('');
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const fetchSubmissions = async () => {
    try {
      setLoading(true);
      const res = await submissionService.getMySubmissions({ page: 1, page_size: 50 });
      setSubmissions(res.data?.items || []);
    } catch (err) {
      console.error('Failed to fetch submissions', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSubmissions();
  }, []);

  const handleFileDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const dropped = e.dataTransfer.files[0];
      setFile(dropped);
      if (!title) {
        setTitle(dropped.name.replace(/\.[^/.]+$/, '').replace(/[_-]/g, ' '));
      }
    }
  };

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      const selected = e.target.files[0];
      setFile(selected);
      if (!title) {
        setTitle(selected.name.replace(/\.[^/.]+$/, '').replace(/[_-]/g, ' '));
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setAlertMsg({ type: 'error', text: 'Please select a project ZIP file to upload.' });
      return;
    }
    if (!title.trim()) {
      setAlertMsg({ type: 'error', text: 'Please provide a Project Title.' });
      return;
    }

    try {
      setUploading(true);
      setAlertMsg(null);
      const formData = new FormData();
      formData.append('file', file);
      formData.append('title', title.trim());
      if (description) formData.append('description', description.trim());
      if (githubUrl) formData.append('github_url', githubUrl.trim());
      if (liveDemoUrl) formData.append('live_demo_url', liveDemoUrl.trim());

      await submissionService.uploadSubmission(formData);

      setAlertMsg({
        type: 'success',
        text: '🎉 Project ZIP uploaded successfully! Your supervising manager has been notified.',
      });
      setShowUploadModal(false);
      setFile(null);
      setTitle('');
      setDescription('');
      setGithubUrl('');
      setLiveDemoUrl('');
      fetchSubmissions();
      setAlertMsg({
        type: 'error',
        text:
          err.response?.data?.message ||
          err.response?.data?.data?.details ||
          err.message ||
          'Failed to upload project file.',
      });
    } finally {
      setUploading(false);
    }
  };

  const handleDownload = async (sub) => {
    try {
      await submissionService.downloadSubmissionBlob(sub.id, sub.file_name);
    } catch (err) {
      alert('Download failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'APPROVED':
        return <Badge variant="success">Approved ✅</Badge>;
      case 'CHANGES_REQUESTED':
        return <Badge variant="danger">Changes Requested ⚠️</Badge>;
      case 'UNDER_REVIEW':
        return <Badge variant="info">Under Review 🔍</Badge>;
      default:
        return <Badge variant="warning">Submitted 🟡</Badge>;
    }
  };

  return (
    <DashboardLayout activePageTitle="Project Uploads">
      <div className="flex flex-col gap-8">
        {/* Header Title & Actions */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Project Submissions</h1>
            <p className="text-sm text-gray-500">
              Upload your complete project ZIP bundles, source code archives, and repository links
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="secondary" onClick={fetchSubmissions} className="gap-2">
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
            </Button>
            <Button
              variant="primary"
              onClick={() => {
                setAlertMsg(null);
                setShowUploadModal(true);
              }}
              className="gap-2 shadow-md shadow-primary/20"
            >
              <UploadCloud className="w-4 h-4" /> Upload Project ZIP
            </Button>
          </div>
        </div>

        {alertMsg && <Alert type={alertMsg.type} message={alertMsg.text} />}

        {/* Quick Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card hover={false} className="p-5 flex items-center gap-4 bg-blue-50/50 border-blue-100">
            <div className="p-3 bg-blue-100 text-blue-700 rounded-xl">
              <FileArchive className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Total Uploads</span>
              <h3 className="text-2xl font-bold text-gray-900">{submissions.length}</h3>
            </div>
          </Card>

          <Card hover={false} className="p-5 flex items-center gap-4 bg-emerald-50/50 border-emerald-100">
            <div className="p-3 bg-emerald-100 text-emerald-700 rounded-xl">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Approved Projects</span>
              <h3 className="text-2xl font-bold text-emerald-700">
                {submissions.filter((s) => s.status === 'APPROVED').length}
              </h3>
            </div>
          </Card>

          <Card hover={false} className="p-5 flex items-center gap-4 bg-amber-50/50 border-amber-100">
            <div className="p-3 bg-amber-100 text-amber-700 rounded-xl">
              <Clock className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Pending Review</span>
              <h3 className="text-2xl font-bold text-amber-700">
                {submissions.filter((s) => s.status === 'SUBMITTED' || s.status === 'UNDER_REVIEW').length}
              </h3>
            </div>
          </Card>
        </div>

        {/* Submissions List Card */}
        <Card hover={false} className="flex flex-col gap-4">
          <div className="border-b border-gray-200 pb-3 flex items-center justify-between">
            <h3 className="text-lg font-bold text-gray-900">Submission History</h3>
            <span className="text-xs text-gray-500">{submissions.length} Project Archive(s)</span>
          </div>

          {loading ? (
            <div className="py-12 text-center text-sm text-gray-400">Loading submissions...</div>
          ) : submissions.length === 0 ? (
            <div className="py-16 text-center flex flex-col items-center gap-3">
              <div className="p-4 bg-gray-50 text-gray-400 rounded-full">
                <UploadCloud className="w-8 h-8" />
              </div>
              <p className="text-gray-600 font-semibold">No project archives uploaded yet</p>
              <p className="text-xs text-gray-400 max-w-sm">
                Upload your project bundle in `.zip` or `.rar` format to submit it to your supervising manager for evaluation.
              </p>
              <Button variant="primary" onClick={() => setShowUploadModal(true)} className="gap-2 mt-2">
                <UploadCloud className="w-4 h-4" /> Upload First Project
              </Button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-gray-200 text-xs font-bold text-gray-500 uppercase bg-gray-50">
                    <th className="py-3 px-4">Project Title</th>
                    <th className="py-3 px-4">ZIP Archive</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4">Submitted On</th>
                    <th className="py-3 px-4">Links & Feedback</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {submissions.map((sub) => (
                    <tr key={sub.id} className="hover:bg-gray-50/70 transition-colors">
                      <td className="py-3.5 px-4">
                        <div className="flex flex-col">
                          <span className="font-bold text-gray-900">{sub.title}</span>
                          {sub.description && (
                            <span className="text-xs text-gray-500 line-clamp-1">{sub.description}</span>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-2">
                          <FileArchive className="w-4 h-4 text-royal-blue shrink-0" />
                          <div className="flex flex-col">
                            <span className="text-xs font-medium text-gray-800 line-clamp-1">{sub.file_name}</span>
                            <span className="text-[10px] text-gray-400">
                              {(sub.file_size_bytes / (1024 * 1024)).toFixed(2)} MB
                            </span>
                          </div>
                        </div>
                      </td>
                      <td className="py-3.5 px-4">{getStatusBadge(sub.status)}</td>
                      <td className="py-3.5 px-4 text-xs text-gray-600">
                        {new Date(sub.created_at).toLocaleDateString()}
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-2">
                          {sub.github_url && (
                            <a
                              href={sub.github_url}
                              target="_blank"
                              rel="noreferrer"
                              className="p-1 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
                              title="GitHub Repository"
                            >
                              <Github className="w-4 h-4" />
                            </a>
                          )}
                          {sub.live_demo_url && (
                            <a
                              href={sub.live_demo_url}
                              target="_blank"
                              rel="noreferrer"
                              className="p-1 text-primary hover:text-blue-700 hover:bg-blue-50 rounded"
                              title="Live Demo"
                            >
                              <ExternalLink className="w-4 h-4" />
                            </a>
                          )}
                          {sub.manager_feedback && (
                            <button
                              onClick={() => setSelectedSubmission(sub)}
                              className="p-1 text-amber-600 hover:text-amber-800 hover:bg-amber-50 rounded flex items-center gap-1 text-xs font-semibold"
                              title="View Manager Feedback"
                            >
                              <MessageSquare className="w-4 h-4" />
                              <span>Feedback</span>
                            </button>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => handleDownload(sub)}
                          className="gap-1.5 text-xs py-1"
                        >
                          <Download className="w-3.5 h-3.5 text-royal-blue" />
                          <span>Download</span>
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {/* Upload Project Modal */}
        <Modal
          isOpen={showUploadModal}
          onClose={() => setShowUploadModal(false)}
          title="Upload Project ZIP Bundle"
        >
          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            {/* Drag and Drop Box */}
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragOver(true);
              }}
              onDragLeave={() => setIsDragOver(false)}
              onDrop={handleFileDrop}
              onClick={() => fileInputRef.current?.click()}
              className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
                isDragOver
                  ? 'border-royal-blue bg-blue-50/60 scale-[1.01]'
                  : file
                  ? 'border-emerald-400 bg-emerald-50/30'
                  : 'border-gray-300 hover:border-royal-blue hover:bg-gray-50'
              }`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".zip,.rar,.tar,.gz,.7z"
                className="hidden"
                onChange={handleFileSelect}
              />
              {file ? (
                <div className="flex flex-col items-center gap-2">
                  <div className="p-3 bg-emerald-100 text-emerald-700 rounded-full">
                    <CheckCircle2 className="w-8 h-8" />
                  </div>
                  <span className="font-bold text-gray-900 text-sm">{file.name}</span>
                  <span className="text-xs text-gray-500">{(file.size / (1024 * 1024)).toFixed(2)} MB • Click to change</span>
                </div>
              ) : (
                <div className="flex flex-col items-center gap-2">
                  <div className="p-3.5 bg-blue-50 text-royal-blue rounded-full">
                    <UploadCloud className="w-8 h-8" />
                  </div>
                  <span className="font-bold text-gray-900 text-sm">Drag and drop your project ZIP file</span>
                  <span className="text-xs text-gray-400">Supports .ZIP, .RAR, .TAR.GZ archives up to 100MB</span>
                </div>
              )}
            </div>

            <FormField label="Project Title" required>
              <Input
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Intern Management Microservice Platform"
                required
              />
            </FormField>

            <FormField label="Submission Notes / Overview">
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Describe key modules, features implemented, and instructions to run..."
                rows={3}
                className="w-full px-3.5 py-2.5 bg-white border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue"
              />
            </FormField>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField label="GitHub Repository URL (Optional)">
                <Input
                  type="url"
                  value={githubUrl}
                  onChange={(e) => setGithubUrl(e.target.value)}
                  placeholder="https://github.com/username/project"
                />
              </FormField>

              <FormField label="Live Demo URL (Optional)">
                <Input
                  type="url"
                  value={liveDemoUrl}
                  onChange={(e) => setLiveDemoUrl(e.target.value)}
                  placeholder="https://my-project.vercel.app"
                />
              </FormField>
            </div>

            <div className="flex items-center justify-end gap-3 mt-4">
              <Button variant="secondary" onClick={() => setShowUploadModal(false)} disabled={uploading}>
                Cancel
              </Button>
              <Button type="submit" variant="primary" loading={uploading} className="gap-2">
                <UploadCloud className="w-4 h-4" /> Submit to Manager
              </Button>
            </div>
          </form>
        </Modal>

        {/* Feedback Viewer Modal */}
        {selectedSubmission && (
          <Modal
            isOpen={!!selectedSubmission}
            onClose={() => setSelectedSubmission(null)}
            title={`Manager Review: ${selectedSubmission.title}`}
          >
            <div className="flex flex-col gap-4">
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-xl border border-gray-200">
                <span className="text-xs font-semibold text-gray-500">Evaluation Status</span>
                {getStatusBadge(selectedSubmission.status)}
              </div>

              <div>
                <span className="text-xs font-bold text-gray-700 uppercase tracking-wider block mb-1.5">
                  Manager Feedback & Notes
                </span>
                <div className="p-4 bg-amber-50/60 border border-amber-200 rounded-xl text-sm text-gray-800 leading-relaxed">
                  {selectedSubmission.manager_feedback || 'No written feedback provided yet.'}
                </div>
              </div>

              <div className="flex justify-end mt-2">
                <Button variant="secondary" onClick={() => setSelectedSubmission(null)}>
                  Close
                </Button>
              </div>
            </div>
          </Modal>
        )}
      </div>
    </DashboardLayout>
  );
};
