import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { FormField } from '../../components/molecules/FormField';
import { Alert } from '../../components/molecules/Alert';
import { Modal } from '../../components/molecules/Modal';
import { submissionService } from '../../services/submissionService';
import {
  FileArchive,
  CheckCircle2,
  Clock,
  AlertCircle,
  ExternalLink,
  Github,
  Download,
  MessageSquare,
  Sparkles,
  RefreshCw,
  Search,
  Filter,
  UserCheck,
} from 'lucide-react';

export const ManagerSubmissionsPage = () => {
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [reviewingSub, setReviewingSub] = useState(null);
  const [reviewStatus, setReviewStatus] = useState('APPROVED');
  const [reviewFeedback, setReviewFeedback] = useState('');
  const [submittingReview, setSubmittingReview] = useState(false);
  const [alertMsg, setAlertMsg] = useState(null);

  const fetchSubmissions = async () => {
    try {
      setLoading(true);
      const res = await submissionService.getManagerSubmissions({
        page: 1,
        page_size: 100,
        status: statusFilter || undefined,
      });
      setSubmissions(res.data?.items || []);
    } catch (err) {
      console.error('Failed to fetch manager submissions', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSubmissions();
  }, [statusFilter]);

  const handleDownload = async (sub) => {
    try {
      await submissionService.downloadSubmissionBlob(sub.id, sub.file_name);
    } catch (err) {
      alert('Download failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const handleOpenReview = (sub) => {
    setReviewingSub(sub);
    setReviewStatus(sub.status === 'SUBMITTED' ? 'APPROVED' : sub.status);
    setReviewFeedback(sub.manager_feedback || '');
  };

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    if (!reviewingSub) return;

    try {
      setSubmittingReview(true);
      await submissionService.reviewSubmission(reviewingSub.id, {
        status: reviewStatus,
        manager_feedback: reviewFeedback.trim(),
      });

      setAlertMsg({
        type: 'success',
        text: `Evaluation saved for '${reviewingSub.title}' and intern has been notified.`,
      });
      setReviewingSub(null);
      fetchSubmissions();
    } catch (err) {
      setAlertMsg({
        type: 'error',
        text: err.response?.data?.message || 'Failed to submit review.',
      });
    } finally {
      setSubmittingReview(false);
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
        return <Badge variant="warning">New Submission 🟡</Badge>;
    }
  };

  const filteredSubmissions = submissions.filter((sub) => {
    if (!searchQuery.trim()) return true;
    const query = searchQuery.toLowerCase();
    return (
      sub.title.toLowerCase().includes(query) ||
      sub.intern_name?.toLowerCase().includes(query) ||
      sub.file_name.toLowerCase().includes(query)
    );
  });

  return (
    <DashboardLayout activePageTitle="Project Submissions">
      <div className="flex flex-col gap-8">
        {/* Header Title & Actions */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Intern Project Submissions</h1>
            <p className="text-sm text-gray-500">
              Download, evaluate, and provide direct feedback on project ZIP archives uploaded by interns
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="secondary" onClick={fetchSubmissions} className="gap-2">
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh Submissions
            </Button>
          </div>
        </div>

        {alertMsg && <Alert type={alertMsg.type} message={alertMsg.text} />}

        {/* 4 Stat Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card hover={false} className="p-5 flex items-center gap-4 bg-blue-50/50 border-blue-100">
            <div className="p-3 bg-blue-100 text-blue-700 rounded-xl">
              <FileArchive className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Total Submissions</span>
              <h3 className="text-2xl font-bold text-gray-900">{submissions.length}</h3>
            </div>
          </Card>

          <Card hover={false} className="p-5 flex items-center gap-4 bg-amber-50/50 border-amber-100">
            <div className="p-3 bg-amber-100 text-amber-700 rounded-xl">
              <Clock className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Pending Evaluation</span>
              <h3 className="text-2xl font-bold text-amber-700">
                {submissions.filter((s) => s.status === 'SUBMITTED' || s.status === 'UNDER_REVIEW').length}
              </h3>
            </div>
          </Card>

          <Card hover={false} className="p-5 flex items-center gap-4 bg-emerald-50/50 border-emerald-100">
            <div className="p-3 bg-emerald-100 text-emerald-700 rounded-xl">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Approved</span>
              <h3 className="text-2xl font-bold text-emerald-700">
                {submissions.filter((s) => s.status === 'APPROVED').length}
              </h3>
            </div>
          </Card>

          <Card hover={false} className="p-5 flex items-center gap-4 bg-red-50/50 border-red-100">
            <div className="p-3 bg-red-100 text-red-700 rounded-xl">
              <AlertCircle className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-semibold text-gray-500">Changes Requested</span>
              <h3 className="text-2xl font-bold text-red-700">
                {submissions.filter((s) => s.status === 'CHANGES_REQUESTED').length}
              </h3>
            </div>
          </Card>
        </div>

        {/* Submissions Table & Search / Filter Controls */}
        <Card hover={false} className="flex flex-col gap-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-200 pb-4">
            <div className="flex items-center gap-3 flex-1 max-w-md">
              <div className="relative w-full">
                <Search className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
                <input
                  type="text"
                  placeholder="Search by project name, intern name..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-9 pr-4 py-2 bg-gray-50 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue"
                />
              </div>
            </div>

            {/* Status Filter Tabs */}
            <div className="flex items-center gap-2 flex-wrap">
              {[
                { label: 'All', value: '' },
                { label: 'Pending Review', value: 'SUBMITTED' },
                { label: 'Approved', value: 'APPROVED' },
                { label: 'Changes Requested', value: 'CHANGES_REQUESTED' },
              ].map((tab) => (
                <button
                  key={tab.value}
                  onClick={() => setStatusFilter(tab.value)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    statusFilter === tab.value
                      ? 'bg-royal-blue text-white shadow-xs'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>

          {loading ? (
            <div className="py-12 text-center text-sm text-gray-400">Loading submissions...</div>
          ) : filteredSubmissions.length === 0 ? (
            <div className="py-16 text-center text-sm text-gray-400 flex flex-col items-center gap-2">
              <FileArchive className="w-8 h-8 text-gray-300" />
              <span>No project submissions matching your filter.</span>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-gray-200 text-xs font-bold text-gray-500 uppercase bg-gray-50">
                    <th className="py-3 px-4">Intern Name</th>
                    <th className="py-3 px-4">Project Title</th>
                    <th className="py-3 px-4">ZIP File & Size</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4">Submitted Date</th>
                    <th className="py-3 px-4">Links & Feedback</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {filteredSubmissions.map((sub) => (
                    <tr key={sub.id} className="hover:bg-gray-50/70 transition-colors">
                      <td className="py-3.5 px-4">
                        <div className="flex flex-col">
                          <span className="font-bold text-gray-900">{sub.intern_name || `Intern #${sub.intern_id}`}</span>
                          <span className="text-xs text-gray-400">{sub.intern_email || ''}</span>
                        </div>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex flex-col max-w-xs">
                          <span className="font-bold text-gray-900 line-clamp-1">{sub.title}</span>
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
                              className="p-1.5 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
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
                              className="p-1.5 text-primary hover:text-blue-700 hover:bg-blue-50 rounded"
                              title="Live Demo"
                            >
                              <ExternalLink className="w-4 h-4" />
                            </a>
                          )}
                          {sub.manager_feedback && (
                            <span
                              className="text-xs text-amber-600 bg-amber-50 px-2 py-0.5 rounded font-medium line-clamp-1 max-w-[120px]"
                              title={sub.manager_feedback}
                            >
                              "{sub.manager_feedback}"
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <Button
                            variant="secondary"
                            size="sm"
                            onClick={() => handleDownload(sub)}
                            className="gap-1.5 text-xs py-1"
                            title="Download project ZIP bundle"
                          >
                            <Download className="w-3.5 h-3.5 text-royal-blue" />
                            <span>Download ZIP</span>
                          </Button>
                          <Button
                            variant="primary"
                            size="sm"
                            onClick={() => handleOpenReview(sub)}
                            className="gap-1.5 text-xs py-1"
                          >
                            <MessageSquare className="w-3.5 h-3.5" />
                            <span>Review</span>
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {/* Manager Review Modal */}
        {reviewingSub && (
          <Modal
            isOpen={!!reviewingSub}
            onClose={() => setReviewingSub(null)}
            title={`Evaluate Submission: ${reviewingSub.title}`}
          >
            <form onSubmit={handleSubmitReview} className="flex flex-col gap-4">
              <div className="p-3 bg-blue-50/60 border border-blue-200 rounded-xl text-xs text-blue-900 flex items-center justify-between">
                <div>
                  <span className="font-bold">{reviewingSub.intern_name || 'Intern'}</span>
                  <span className="text-blue-600 block mt-0.5">File: {reviewingSub.file_name}</span>
                </div>
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => handleDownload(reviewingSub)}
                  className="gap-1 text-xs"
                >
                  <Download className="w-3.5 h-3.5" /> Download ZIP
                </Button>
              </div>

              <FormField label="Evaluation Decision" required>
                <div className="grid grid-cols-3 gap-3">
                  {[
                    { label: 'Approve Project', value: 'APPROVED', color: 'border-emerald-400 bg-emerald-50 text-emerald-800' },
                    { label: 'Request Changes', value: 'CHANGES_REQUESTED', color: 'border-red-400 bg-red-50 text-red-800' },
                    { label: 'Under Review', value: 'UNDER_REVIEW', color: 'border-blue-400 bg-blue-50 text-blue-800' },
                  ].map((opt) => (
                    <button
                      key={opt.value}
                      type="button"
                      onClick={() => setReviewStatus(opt.value)}
                      className={`p-2.5 rounded-xl border text-xs font-bold text-center transition-all ${
                        reviewStatus === opt.value
                          ? `${opt.color} ring-2 ring-royal-blue/30 shadow-xs`
                          : 'border-gray-200 bg-gray-50 text-gray-600 hover:bg-gray-100'
                      }`}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>
              </FormField>

              <FormField label="Manager Feedback & Recommendations" required>
                <textarea
                  value={reviewFeedback}
                  onChange={(e) => setReviewFeedback(e.target.value)}
                  placeholder="Provide constructive feedback, code quality evaluation, or requested changes..."
                  rows={4}
                  required
                  className="w-full px-3.5 py-2.5 bg-white border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue"
                />
              </FormField>

              <div className="flex items-center justify-end gap-3 mt-4">
                <Button variant="secondary" onClick={() => setReviewingSub(null)} disabled={submittingReview}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary" loading={submittingReview} className="gap-2">
                  <UserCheck className="w-4 h-4" /> Save & Notify Intern
                </Button>
              </div>
            </form>
          </Modal>
        )}
      </div>
    </DashboardLayout>
  );
};
