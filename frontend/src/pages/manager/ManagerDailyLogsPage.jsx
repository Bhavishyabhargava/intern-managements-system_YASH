import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { dailyLogService } from '../../services/dailyLogService';
import { useAuth } from '../../context/AuthContext';
import {
  CalendarCheck,
  CheckCircle2,
  XCircle,
  Clock,
  Search,
  Filter,
  ExternalLink,
  User,
  GraduationCap,
  Calendar,
  RefreshCw,
  AlertCircle,
  FileText,
  X,
  Send,
  Check,
  ArrowUpRight,
} from 'lucide-react';
import { clsx } from 'clsx';

export const ManagerDailyLogsPage = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('PENDING');
  const [searchQuery, setSearchQuery] = useState('');
  const [reviewingLogId, setReviewingLogId] = useState(null);

  // Decline Feedback Modal State
  const [declineModalLog, setDeclineModalLog] = useState(null);
  const [declineFeedback, setDeclineFeedback] = useState('');
  const [actionLoading, setActionLoading] = useState(false);
  const [alertMsg, setAlertMsg] = useState(null);

  useEffect(() => {
    fetchInitialData();
  }, []);

  useEffect(() => {
    fetchLogsList();
  }, [statusFilter]);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      await Promise.all([fetchStats(), fetchLogsList()]);
    } catch (err) {
      console.error('Failed to load manager daily logs:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const data = await dailyLogService.getManagerStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch manager stats:', err);
    }
  };

  const fetchLogsList = async () => {
    try {
      const data = await dailyLogService.getManagerLogs({
        status: statusFilter === 'ALL' ? undefined : statusFilter,
        page_size: 50,
      });
      setLogs(data.items || []);
    } catch (err) {
      console.error('Failed to fetch manager logs list:', err);
    }
  };

  const handleAccept = async (logId) => {
    try {
      setReviewingLogId(logId);
      setActionLoading(true);
      await dailyLogService.reviewLog(logId, {
        status: 'ACCEPTED',
        feedback: 'Approved by department manager.',
      });

      setAlertMsg({ type: 'success', text: 'Daily task log approved successfully.' });
      await Promise.all([fetchStats(), fetchLogsList()]);
    } catch (err) {
      console.error('Failed to accept log:', err);
      setAlertMsg({ type: 'error', text: 'Failed to accept log. Please try again.' });
    } finally {
      setReviewingLogId(null);
      setActionLoading(false);
    }
  };

  const handleOpenDeclineModal = (log) => {
    setDeclineModalLog(log);
    setDeclineFeedback('');
  };

  const handleConfirmDecline = async () => {
    if (!declineModalLog) return;
    try {
      setActionLoading(true);
      await dailyLogService.reviewLog(declineModalLog.id, {
        status: 'DECLINED',
        feedback: declineFeedback.trim() || 'Please provide more details on completed activities and resubmit.',
      });

      setAlertMsg({ type: 'success', text: 'Daily log marked as revision required.' });
      setDeclineModalLog(null);
      await Promise.all([fetchStats(), fetchLogsList()]);
    } catch (err) {
      console.error('Failed to decline log:', err);
      setAlertMsg({ type: 'error', text: 'Failed to submit review. Please try again.' });
    } finally {
      setActionLoading(false);
    }
  };

  const filteredLogs = logs.filter((log) => {
    const internName = log.intern?.full_name?.toLowerCase() || '';
    const internCollege = log.intern?.college?.toLowerCase() || '';
    const title = log.title?.toLowerCase() || '';
    const q = searchQuery.toLowerCase();
    return internName.includes(q) || internCollege.includes(q) || title.includes(q);
  });

  const getStatusBadge = (status) => {
    switch (status) {
      case 'ACCEPTED':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <Check className="w-3.5 h-3.5 text-emerald-600" /> Approved
          </span>
        );
      case 'DECLINED':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <XCircle className="w-3.5 h-3.5 text-rose-600" /> Revision Required
          </span>
        );
      case 'PENDING':
      default:
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <Clock className="w-3.5 h-3.5 text-amber-600" /> Awaiting Review
          </span>
        );
    }
  };

  return (
    <DashboardLayout activePageTitle="Daily Task Reviews">
      <div className="space-y-6 pb-12 max-w-7xl mx-auto">
        {/* Executive SaaS Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-200/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h1 className="text-xl md:text-2xl font-bold text-gray-900 tracking-tight">
                Daily Task Reviews
              </h1>
              <span className="px-2.5 py-0.5 rounded-md bg-blue-50 text-royal-blue text-[11px] font-semibold border border-blue-100">
                Supervisor Portal
              </span>
            </div>
            <p className="text-xs md:text-sm text-gray-500">
              Review, approve, or request revisions on daily logs submitted by supervised team interns.
            </p>
          </div>
          <div className="flex items-center gap-2.5 self-start md:self-auto">
            <button
              onClick={fetchInitialData}
              className="px-3.5 py-2 rounded-lg bg-white hover:bg-gray-50 text-gray-700 text-xs font-semibold flex items-center gap-2 border border-gray-200 shadow-2xs transition-all cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5 text-gray-500" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* 4 Clean Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Pending Reviews
              </span>
              <span className="p-1.5 rounded-md bg-amber-50 text-amber-600">
                <Clock className="w-4 h-4" />
              </span>
            </div>
            <div>
              <div className="text-2xl font-bold text-amber-600 tracking-tight">
                {stats?.pending_count || 0}
              </div>
              <p className="text-[11px] text-gray-400 mt-1 font-medium">
                Requires your sign-off
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Approved Logs
              </span>
              <span className="p-1.5 rounded-md bg-emerald-50 text-emerald-600">
                <Check className="w-4 h-4" />
              </span>
            </div>
            <div>
              <div className="text-2xl font-bold text-emerald-600 tracking-tight">
                {stats?.accepted_count || 0}
              </div>
              <p className="text-[11px] text-gray-400 mt-1 font-medium">
                Accepted team deliverables
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Revisions Requested
              </span>
              <span className="p-1.5 rounded-md bg-rose-50 text-rose-600">
                <XCircle className="w-4 h-4" />
              </span>
            </div>
            <div>
              <div className="text-2xl font-bold text-rose-600 tracking-tight">
                {stats?.declined_count || 0}
              </div>
              <p className="text-[11px] text-gray-400 mt-1 font-medium">
                Returned with feedback
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Total Submissions
              </span>
              <span className="p-1.5 rounded-md bg-gray-100 text-gray-600">
                <FileText className="w-4 h-4" />
              </span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-900 tracking-tight">
                {stats?.total_submitted || 0}
              </div>
              <p className="text-[11px] text-gray-400 mt-1 font-medium">
                Logs submitted to date
              </p>
            </div>
          </div>
        </div>

        {/* Alert Feedback */}
        {alertMsg && (
          <div
            className={clsx(
              'p-4 rounded-xl text-xs flex items-center justify-between shadow-2xs',
              alertMsg.type === 'success'
                ? 'bg-emerald-50 border border-emerald-200 text-emerald-800'
                : 'bg-rose-50 border border-rose-200 text-rose-800'
            )}
          >
            <div className="flex items-center gap-2">
              {alertMsg.type === 'success' ? (
                <Check className="w-4 h-4 text-emerald-600 shrink-0" />
              ) : (
                <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
              )}
              <span className="font-semibold">{alertMsg.text}</span>
            </div>
            <button onClick={() => setAlertMsg(null)} className="text-gray-400 hover:text-gray-600">
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Filter & Search Bar */}
        <div className="bg-white p-4 rounded-xl border border-gray-200/80 shadow-2xs flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="relative w-full sm:w-80">
            <Search className="w-4 h-4 text-gray-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search by intern name, college, title..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-4 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue"
            />
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto">
            <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider flex items-center gap-1">
              <Filter className="w-3.5 h-3.5 text-royal-blue" /> Status:
            </span>
            <div className="flex items-center gap-1 bg-gray-50 p-1 rounded-lg border border-gray-200">
              {['ALL', 'PENDING', 'ACCEPTED', 'DECLINED'].map((st) => (
                <button
                  key={st}
                  onClick={() => setStatusFilter(st)}
                  className={clsx(
                    'px-3 py-1.5 rounded-md text-xs font-semibold transition-all cursor-pointer',
                    statusFilter === st
                      ? 'bg-royal-blue text-white shadow-2xs'
                      : 'text-gray-600 hover:bg-gray-200/70'
                  )}
                >
                  {st === 'PENDING' ? 'Pending' : st.charAt(0) + st.slice(1).toLowerCase()}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Review Cards List */}
        <div className="space-y-4">
          {loading ? (
            <div className="p-12 text-center text-xs text-gray-400 font-medium">
              Loading daily task logs...
            </div>
          ) : filteredLogs.length === 0 ? (
            <div className="p-12 bg-white rounded-xl border border-gray-200 text-center text-gray-400 space-y-2">
              <CalendarCheck className="w-10 h-10 text-gray-300 mx-auto" />
              <h4 className="text-sm font-bold text-gray-700">No Daily Task Logs Found</h4>
              <p className="text-xs max-w-sm mx-auto">
                No logs match the current filter criteria. Intern submissions will appear here.
              </p>
            </div>
          ) : (
            filteredLogs.map((log) => {
              const isPending = log.status === 'PENDING';
              return (
                <div
                  key={log.id}
                  className="bg-white rounded-xl border border-gray-200/80 shadow-2xs p-6 space-y-4 hover:border-gray-300 transition-all"
                >
                  {/* Top Row: Intern Info & Status */}
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-gray-100 pb-4">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-royal-blue to-indigo-600 text-white flex items-center justify-center font-bold text-sm shadow-xs">
                        {log.intern?.full_name?.charAt(0)?.toUpperCase() || 'I'}
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-sm font-bold text-gray-900">{log.intern?.full_name}</h3>
                          <span className="px-2 py-0.2 bg-blue-50 text-royal-blue rounded text-[10px] font-semibold uppercase">
                            Intern
                          </span>
                        </div>
                        <div className="flex items-center gap-3 text-xs text-gray-500 mt-0.5">
                          {log.intern?.college && (
                            <span className="flex items-center gap-1">
                              <GraduationCap className="w-3.5 h-3.5 text-gray-400" />
                              {log.intern.college}
                            </span>
                          )}
                          <span className="text-gray-300">•</span>
                          <span>{log.intern?.email}</span>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 self-end sm:self-auto">
                      <div className="text-right">
                        <span className="text-xs font-bold text-gray-900 flex items-center gap-1">
                          <Calendar className="w-3.5 h-3.5 text-royal-blue" />
                          {new Date(log.log_date).toLocaleDateString([], {
                            month: 'short',
                            day: 'numeric',
                            year: 'numeric',
                          })}
                        </span>
                        <span className="text-[11px] text-gray-500 font-medium">{log.hours_spent}h logged</span>
                      </div>
                      {getStatusBadge(log.status)}
                    </div>
                  </div>

                  {/* Body Content */}
                  <div className="space-y-3">
                    <h4 className="text-sm font-bold text-gray-900">{log.title}</h4>

                    <div className="bg-gray-50/70 rounded-lg p-4 border border-gray-100 space-y-3">
                      <div>
                        <span className="text-[11px] font-bold text-gray-700 uppercase tracking-wider">
                          Tasks Completed:
                        </span>
                        <p className="text-xs text-gray-800 mt-1 whitespace-pre-wrap leading-relaxed">
                          {log.tasks_completed}
                        </p>
                      </div>

                      {log.tasks_planned && (
                        <div className="pt-2 border-t border-gray-200/60">
                          <span className="text-[11px] font-bold text-gray-700 uppercase tracking-wider">
                            Planned for Tomorrow:
                          </span>
                          <p className="text-xs text-gray-700 mt-1 whitespace-pre-wrap leading-relaxed">
                            {log.tasks_planned}
                          </p>
                        </div>
                      )}

                      {log.challenges_blockers && (
                        <div className="pt-2 border-t border-gray-200/60">
                          <span className="text-[11px] font-bold text-rose-700 uppercase tracking-wider flex items-center gap-1">
                            <AlertCircle className="w-3.5 h-3.5" /> Blockers / Difficulties:
                          </span>
                          <p className="text-xs text-rose-800 mt-1">{log.challenges_blockers}</p>
                        </div>
                      )}

                      {log.link_url && (
                        <div className="pt-2 border-t border-gray-200/60 flex items-center gap-2">
                          <span className="text-[11px] font-bold text-gray-700 uppercase tracking-wider">
                            Deliverable:
                          </span>
                          <a
                            href={log.link_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 px-2.5 py-1 bg-white hover:bg-blue-50 border border-gray-200 text-royal-blue rounded-md text-xs font-semibold transition-all shadow-2xs hover:underline"
                          >
                            <span>Open Attachment / PR</span>
                            <ArrowUpRight className="w-3 h-3" />
                          </a>
                        </div>
                      )}
                    </div>

                    {/* Manager Feedback Display if Declined */}
                    {log.status === 'DECLINED' && log.manager_feedback && (
                      <div className="p-3.5 bg-rose-50 border border-rose-200 rounded-lg text-xs space-y-1">
                        <span className="font-bold text-rose-700">Manager Revision Feedback:</span>
                        <p className="text-rose-800">{log.manager_feedback}</p>
                      </div>
                    )}
                  </div>

                  {/* Actions Bar */}
                  {isPending && (
                    <div className="flex items-center justify-end gap-3 pt-3 border-t border-gray-100">
                      <button
                        onClick={() => handleOpenDeclineModal(log)}
                        disabled={actionLoading}
                        className="px-3.5 py-2 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 font-semibold text-xs flex items-center gap-1.5 border border-rose-200 transition-all cursor-pointer"
                      >
                        <XCircle className="w-3.5 h-3.5" />
                        <span>Decline / Request Revision</span>
                      </button>

                      <button
                        onClick={() => handleAccept(log.id)}
                        disabled={actionLoading && reviewingLogId === log.id}
                        className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs flex items-center gap-1.5 transition-all cursor-pointer shadow-2xs"
                      >
                        <Check className="w-3.5 h-3.5" />
                        <span>{actionLoading && reviewingLogId === log.id ? 'Approving...' : 'Approve & Accept'}</span>
                      </button>
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>

        {/* Decline Feedback Modal */}
        {declineModalLog && (
          <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-xs flex items-center justify-center p-4 animate-fadeIn">
            <div className="bg-white rounded-xl shadow-lg max-w-lg w-full p-6 space-y-4 border border-gray-200">
              <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                <div className="flex items-center gap-2 text-rose-700">
                  <XCircle className="w-5 h-5" />
                  <h3 className="text-sm font-bold">Request Revision / Decline Log</h3>
                </div>
                <button
                  onClick={() => setDeclineModalLog(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <p className="text-xs text-gray-600 leading-relaxed">
                Provide guidance for <strong className="text-gray-900">{declineModalLog.intern?.full_name}</strong> on their log for{' '}
                <strong className="text-gray-900">{new Date(declineModalLog.log_date).toLocaleDateString()}</strong>:
              </p>

              <div>
                <textarea
                  rows={4}
                  placeholder="e.g. Please clarify what modules were tested and attach the PR link before resubmission."
                  value={declineFeedback}
                  onChange={(e) => setDeclineFeedback(e.target.value)}
                  className="w-full p-3 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-rose-500/20 focus:border-rose-500 transition-all font-sans"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-2">
                <button
                  onClick={() => setDeclineModalLog(null)}
                  className="px-4 py-2 rounded-lg text-xs font-semibold text-gray-600 hover:bg-gray-100 transition-all"
                >
                  Cancel
                </button>
                <button
                  onClick={handleConfirmDecline}
                  disabled={actionLoading}
                  className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-semibold flex items-center gap-2 shadow-2xs transition-all cursor-pointer"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>{actionLoading ? 'Submitting...' : 'Send Revision Request'}</span>
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default ManagerDailyLogsPage;
