import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { dailyLogService } from '../../services/dailyLogService';
import { useAuth } from '../../context/AuthContext';
import {
  CalendarCheck,
  Clock,
  CheckCircle2,
  AlertCircle,
  XCircle,
  Plus,
  Send,
  Calendar,
  ExternalLink,
  FileText,
  Filter,
  RefreshCw,
  TrendingUp,
  Check,
  ArrowUpRight,
} from 'lucide-react';
import { clsx } from 'clsx';

export const InternDailyLogsPage = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [selectedDate, setSelectedDate] = useState(
    new Date().toISOString().split('T')[0]
  );

  // Form State
  const [formData, setFormData] = useState({
    title: '',
    tasks_completed: '',
    tasks_planned: '',
    challenges_blockers: '',
    hours_spent: 8.0,
    link_url: '',
  });

  const [currentLogForDate, setCurrentLogForDate] = useState(null);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    fetchInitialData();
  }, []);

  useEffect(() => {
    fetchLogForSelectedDate(selectedDate);
  }, [selectedDate]);

  useEffect(() => {
    fetchLogsList();
  }, [statusFilter]);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      await Promise.all([fetchStats(), fetchLogsList(), fetchLogForSelectedDate(selectedDate)]);
    } catch (err) {
      console.error('Failed to load daily logs data:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const data = await dailyLogService.getMyStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    }
  };

  const fetchLogsList = async () => {
    try {
      const data = await dailyLogService.getMyLogs({
        status: statusFilter === 'ALL' ? undefined : statusFilter,
        page_size: 50,
      });
      setLogs(data.items || []);
    } catch (err) {
      console.error('Failed to fetch logs list:', err);
    }
  };

  const fetchLogForSelectedDate = async (dateStr) => {
    try {
      const data = await dailyLogService.getMyLogByDate(dateStr);
      if (data) {
        setCurrentLogForDate(data);
        setFormData({
          title: data.title || '',
          tasks_completed: data.tasks_completed || '',
          tasks_planned: data.tasks_planned || '',
          challenges_blockers: data.challenges_blockers || '',
          hours_spent: data.hours_spent || 8.0,
          link_url: data.link_url || '',
        });
      } else {
        setCurrentLogForDate(null);
        setFormData({
          title: '',
          tasks_completed: '',
          tasks_planned: '',
          challenges_blockers: '',
          hours_spent: 8.0,
          link_url: '',
        });
      }
    } catch (err) {
      console.error('Failed to fetch log for date:', err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.title.trim() || !formData.tasks_completed.trim()) {
      setMessage({ type: 'error', text: 'Please enter the task title and completed activities.' });
      return;
    }

    try {
      setSubmitting(true);
      setMessage(null);
      await dailyLogService.submitDailyLog({
        log_date: selectedDate,
        title: formData.title,
        tasks_completed: formData.tasks_completed,
        tasks_planned: formData.tasks_planned,
        challenges_blockers: formData.challenges_blockers,
        hours_spent: parseFloat(formData.hours_spent) || 8.0,
        link_url: formData.link_url,
      });

      setMessage({ type: 'success', text: 'Daily task log saved and submitted for review.' });
      await Promise.all([fetchStats(), fetchLogsList(), fetchLogForSelectedDate(selectedDate)]);
    } catch (err) {
      console.error('Failed to submit daily log:', err);
      const errMsg = err.response?.data?.detail || 'Failed to submit daily log. Please try again.';
      setMessage({ type: 'error', text: errMsg });
    } finally {
      setSubmitting(false);
    }
  };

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
            <Clock className="w-3.5 h-3.5 text-amber-600" /> In Review
          </span>
        );
    }
  };

  const isAccepted = currentLogForDate?.status === 'ACCEPTED';

  return (
    <DashboardLayout activePageTitle="Daily Task Logs">
      <div className="space-y-6 pb-12 max-w-7xl mx-auto">
        {/* Executive SaaS Page Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-200/80 pb-5">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h1 className="text-xl md:text-2xl font-bold text-gray-900 tracking-tight">
                Daily Work Logs
              </h1>
              <span className="px-2.5 py-0.5 rounded-md bg-blue-50 text-royal-blue text-[11px] font-semibold border border-blue-100">
                Internship Diary
              </span>
            </div>
            <p className="text-xs md:text-sm text-gray-500">
              Record daily accomplishments, hours spent, next-day plans, and track supervisor reviews.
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

        {/* 4 Professional Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Card 1: Total Submitted */}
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
                Days logged across internship
              </p>
            </div>
          </div>

          {/* Card 2: Accepted */}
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
                Verified by supervisor
              </p>
            </div>
          </div>

          {/* Card 3: Pending */}
          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Pending Review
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
                Awaiting manager sign-off
              </p>
            </div>
          </div>

          {/* Card 4: Hours Logged */}
          <div className="bg-white p-5 rounded-xl border border-gray-200/80 shadow-2xs hover:border-gray-300 transition-all flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Total Work Hours
              </span>
              <span className="p-1.5 rounded-md bg-blue-50 text-royal-blue">
                <TrendingUp className="w-4 h-4" />
              </span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-900 tracking-tight">
                {stats?.total_hours_logged || 0}h
              </div>
              <p className="text-[11px] text-gray-400 mt-1 font-medium">
                Cumulative logged hours
              </p>
            </div>
          </div>
        </div>

        {/* Form and Submission Section */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Main Log Editor Form */}
          <div className="lg:col-span-7 bg-white rounded-xl border border-gray-200/80 shadow-2xs p-6 space-y-5">
            <div className="flex items-center justify-between border-b border-gray-100 pb-4">
              <div>
                <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">
                  {currentLogForDate ? 'Edit Work Log' : 'New Daily Work Log'}
                </h2>
                <p className="text-xs text-gray-500 mt-0.5">
                  Record detailed accomplishments for the selected date
                </p>
              </div>
              {currentLogForDate && getStatusBadge(currentLogForDate.status)}
            </div>

            {/* Manager Feedback Banner (if Declined) */}
            {currentLogForDate?.status === 'DECLINED' && currentLogForDate.manager_feedback && (
              <div className="p-4 bg-rose-50/80 border border-rose-200 rounded-lg space-y-1">
                <div className="flex items-center gap-2 text-xs font-bold text-rose-700">
                  <AlertCircle className="w-4 h-4 text-rose-600" /> Manager Revision Feedback:
                </div>
                <p className="text-xs text-rose-800 leading-relaxed pl-6">
                  {currentLogForDate.manager_feedback}
                </p>
              </div>
            )}

            {/* Lock Notice if Accepted */}
            {isAccepted && (
              <div className="p-3.5 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-lg text-xs flex items-center gap-2">
                <Check className="w-4 h-4 text-emerald-600 shrink-0" />
                <span>This daily log was approved by your manager and is locked.</span>
              </div>
            )}

            {message && (
              <div
                className={clsx(
                  'p-3.5 rounded-lg text-xs flex items-center gap-2',
                  message.type === 'success'
                    ? 'bg-emerald-50 border border-emerald-200 text-emerald-800'
                    : 'bg-rose-50 border border-rose-200 text-rose-800'
                )}
              >
                {message.type === 'success' ? (
                  <Check className="w-4 h-4 text-emerald-600 shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                )}
                <span>{message.text}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Date & Hours Row */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">
                    Log Date
                  </label>
                  <input
                    type="date"
                    value={selectedDate}
                    onChange={(e) => setSelectedDate(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">
                    Hours Spent
                  </label>
                  <input
                    type="number"
                    step="0.5"
                    min="0.5"
                    max="24"
                    disabled={isAccepted}
                    value={formData.hours_spent}
                    onChange={(e) => setFormData({ ...formData, hours_spent: e.target.value })}
                    className="w-full px-3 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400"
                  />
                </div>
              </div>

              {/* Title */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">
                  Task Summary / Title <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  placeholder="e.g. Implemented User Authentication & Unit Testing"
                  disabled={isAccepted}
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="w-full px-3 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400"
                />
              </div>

              {/* Tasks Completed */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">
                  Completed Tasks Today <span className="text-red-500">*</span>
                </label>
                <textarea
                  rows={4}
                  placeholder="• Developed backend endpoints&#10;• Configured PostgreSQL schema migrations&#10;• Tested edge case validations"
                  disabled={isAccepted}
                  value={formData.tasks_completed}
                  onChange={(e) => setFormData({ ...formData, tasks_completed: e.target.value })}
                  className="w-full p-3 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400 font-sans"
                />
              </div>

              {/* Tasks Planned (Tomorrow) */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">
                  Planned for Next Working Day
                </label>
                <textarea
                  rows={2}
                  placeholder="• Complete frontend integration&#10;• Document API schema endpoints"
                  disabled={isAccepted}
                  value={formData.tasks_planned}
                  onChange={(e) => setFormData({ ...formData, tasks_planned: e.target.value })}
                  className="w-full p-3 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400 font-sans"
                />
              </div>

              {/* Challenges / Blockers */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">
                  Blockers / Difficulties Faced (Optional)
                </label>
                <input
                  type="text"
                  placeholder="e.g. Awaiting environment keys approval"
                  disabled={isAccepted}
                  value={formData.challenges_blockers}
                  onChange={(e) => setFormData({ ...formData, challenges_blockers: e.target.value })}
                  className="w-full px-3 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400"
                />
              </div>

              {/* Link / URL */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">
                  Deliverable Link / GitHub PR (Optional)
                </label>
                <input
                  type="url"
                  placeholder="https://github.com/org/repo/pull/123"
                  disabled={isAccepted}
                  value={formData.link_url}
                  onChange={(e) => setFormData({ ...formData, link_url: e.target.value })}
                  className="w-full px-3 py-2 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/20 focus:border-royal-blue transition-all disabled:bg-gray-100 disabled:text-gray-400"
                />
              </div>

              {/* Submit Action */}
              {!isAccepted && (
                <div className="pt-2">
                  <button
                    type="submit"
                    disabled={submitting}
                    className="w-full py-2.5 px-4 rounded-lg bg-royal-blue hover:bg-blue-700 text-white font-semibold text-xs flex items-center justify-center gap-2 shadow-2xs transition-all cursor-pointer disabled:bg-gray-300"
                  >
                    <Send className="w-3.5 h-3.5" />
                    <span>
                      {submitting
                        ? 'Saving...'
                        : currentLogForDate
                        ? 'Update & Resubmit Daily Log'
                        : 'Submit Daily Log for Review'}
                    </span>
                  </button>
                </div>
              )}
            </form>
          </div>

          {/* Right Column: Submitted Logs History Timeline */}
          <div className="lg:col-span-5 space-y-4">
            <div className="bg-white rounded-xl border border-gray-200/80 shadow-2xs p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                <div>
                  <h3 className="text-xs font-bold text-gray-900 uppercase tracking-wider">Log History</h3>
                  <p className="text-[11px] text-gray-400 mt-0.5">Click any entry to view or edit</p>
                </div>
                {/* Filter */}
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="px-2.5 py-1 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none text-gray-700 font-medium"
                >
                  <option value="ALL">All Statuses</option>
                  <option value="PENDING">In Review</option>
                  <option value="ACCEPTED">Approved</option>
                  <option value="DECLINED">Needs Revision</option>
                </select>
              </div>

              {/* Scrollable list */}
              <div className="space-y-2.5 max-h-[560px] overflow-y-auto pr-1 custom-scrollbar">
                {logs.length === 0 ? (
                  <div className="p-8 text-center text-xs text-gray-400">
                    No task logs found for selected filter.
                  </div>
                ) : (
                  logs.map((log) => {
                    const isSelected = selectedDate === log.log_date;
                    return (
                      <div
                        key={log.id}
                        onClick={() => setSelectedDate(log.log_date)}
                        className={clsx(
                          'p-3.5 rounded-lg border transition-all cursor-pointer space-y-1.5',
                          isSelected
                            ? 'bg-blue-50/70 border-royal-blue shadow-2xs'
                            : 'bg-white hover:bg-gray-50/80 border-gray-200/80'
                        )}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-xs font-bold text-gray-800 flex items-center gap-1.5">
                            <Calendar className="w-3.5 h-3.5 text-royal-blue" />
                            {new Date(log.log_date).toLocaleDateString([], {
                              month: 'short',
                              day: 'numeric',
                              year: 'numeric',
                            })}
                          </span>
                          {getStatusBadge(log.status)}
                        </div>

                        <h4 className="text-xs font-semibold text-gray-900 truncate">
                          {log.title}
                        </h4>

                        <p className="text-[11px] text-gray-500 line-clamp-2 leading-relaxed">
                          {log.tasks_completed}
                        </p>

                        <div className="flex items-center justify-between text-[10px] text-gray-400 pt-1.5 border-t border-gray-100">
                          <span className="font-medium">{log.hours_spent}h logged</span>
                          {log.link_url && (
                            <a
                              href={log.link_url}
                              target="_blank"
                              rel="noreferrer"
                              onClick={(e) => e.stopPropagation()}
                              className="text-royal-blue font-semibold flex items-center gap-0.5 hover:underline"
                            >
                              <span>Attachment</span>
                              <ArrowUpRight className="w-3 h-3" />
                            </a>
                          )}
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default InternDailyLogsPage;
