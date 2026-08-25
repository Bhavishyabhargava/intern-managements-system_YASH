import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { StatCard } from '../../components/molecules/StatCard';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { AIInsightsCard } from '../../components/molecules/AIInsightsCard';
import { AIWorkloadForecast } from '../../components/molecules/AIWorkloadForecast';
import { AIEmailComposer } from '../../components/molecules/AIEmailComposer';
import { ScheduleMeetingModal } from '../../components/molecules/ScheduleMeetingModal';
import { managerService } from '../../services/managerService';
import { aiService } from '../../services/aiService';
import { Users, Briefcase, CheckSquare, CalendarDays, Plus, Mail, Video, Sparkles, FolderArchive, Search, MessageSquare } from 'lucide-react';

export const ManagerDashboardPage = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [interns, setInterns] = useState([]);
  const [internSearch, setInternSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [aiInsights, setAiInsights] = useState(null);
  const [aiWorkload, setAiWorkload] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [showMeetingModal, setShowMeetingModal] = useState(false);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const [dashRes, internsRes] = await Promise.all([
          managerService.getDashboard(),
          managerService.listInterns({ page_size: 100 }),
        ]);
        setStats(dashRes.data);
        const internItems = internsRes.data?.items || [];
        setInterns(internItems);

        // Fetch AI Performance Insights & Workload Forecast
        if (dashRes.data) {
          fetchAiAnalytics(dashRes.data, internItems);
        }
      } catch (err) {
        console.error('Failed to load manager dashboard', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  const fetchAiAnalytics = async (dashboardStats, internsList) => {
    try {
      setAiLoading(true);
      const totalT =
        (dashboardStats.tasks_summary?.todo || 0) +
        (dashboardStats.tasks_summary?.in_progress || 0) +
        (dashboardStats.tasks_summary?.completed || 0) +
        (dashboardStats.tasks_summary?.blocked || 0) || 1;
      const compCount = dashboardStats.tasks_summary?.completed || 0;
      const inProgCount = dashboardStats.tasks_summary?.in_progress || 0;
      const avgProgress = totalT > 0 ? Math.round(((compCount * 100) + (inProgCount * 50)) / totalT) : 75;

      const candidates = internsList.map((i) => ({
        id: i.id,
        name: i.user?.full_name || `Intern #${i.id}`,
        skills: ["React", "FastAPI", "PostgreSQL"],
        major: i.major || "Computer Science",
        active_tasks_count: Math.floor(Math.random() * 3) + 1,
      }));

      const [insightsRes, workloadRes] = await Promise.all([
        aiService.getPerformanceInsights({
          intern_name: "Team Interns",
          completed_tasks_count: compCount,
          in_progress_tasks_count: inProgCount,
          attendance_rate: 94.0,
          average_task_progress: avgProgress,
          timeframe_days: 30,
        }),
        aiService.forecastWorkload({
          manager_name: "Department Manager",
          timeframe_weeks: 2,
          interns: candidates.length > 0 ? candidates : [
            { id: 1, name: "Rahul Sharma", active_tasks_count: 2, skills: ["React", "CSS"] },
            { id: 2, name: "Adarsh Pillai", active_tasks_count: 3, skills: ["FastAPI", "SQL"] }
          ],
        }),
      ]);

      if (insightsRes.data) setAiInsights(insightsRes.data);
      if (workloadRes.data) setAiWorkload(workloadRes.data);
    } catch (err) {
      console.error('Failed to generate AI analytics', err);
    } finally {
      setAiLoading(false);
    }
  };

  const totalTasks =
    (stats?.tasks_summary?.todo || 0) +
    (stats?.tasks_summary?.in_progress || 0) +
    (stats?.tasks_summary?.completed || 0) +
    (stats?.tasks_summary?.blocked || 0) || 1;

  const completedCount = stats?.tasks_summary?.completed || 0;
  const inProgressCount = stats?.tasks_summary?.in_progress || 0;
  const blockedCount = stats?.tasks_summary?.blocked || 0;

  const completedPct = Math.round((completedCount / totalTasks) * 100);
  const inProgressPct = Math.round((inProgressCount / totalTasks) * 100);

  return (
    <DashboardLayout activePageTitle="Manager Dashboard">
      <div className="flex flex-col gap-8">
        {/* Header Title & Actions */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Department Dashboard</h1>
            <p className="text-sm text-gray-500">Overview of assigned team interns, projects & tasks</p>
          </div>
          <div className="flex items-center gap-3">
            <Button
              variant="secondary"
              onClick={() => navigate('/manager/submissions')}
              className="gap-2 border-indigo-300 text-indigo-700 hover:bg-indigo-50"
            >
              <FolderArchive className="w-4 h-4" /> Project Submissions
            </Button>
            <Button
              variant="secondary"
              onClick={() => navigate('/manager/chat')}
              className="gap-2 border-blue-300 text-royal-blue hover:bg-blue-50"
            >
              <MessageSquare className="w-4 h-4" /> 1-on-1 Chat
            </Button>
            <Button
              variant="secondary"
              onClick={() => setShowMeetingModal(true)}
              className="gap-2 border-emerald-300 text-emerald-700 hover:bg-emerald-50"
            >
              <Video className="w-4 h-4" /> 1-on-1 Sync Meeting
            </Button>
            <Button
              variant="secondary"
              onClick={() => setShowEmailModal(true)}
              className="gap-2 border-primary/30 text-primary hover:bg-blue-50"
            >
              <Mail className="w-4 h-4" /> AI Email Composer
            </Button>
            <Button variant="secondary" onClick={() => navigate('/manager/interns')} className="gap-2">
              <Plus className="w-4 h-4" /> Register Intern
            </Button>
            <Button variant="primary" onClick={() => navigate('/manager/tasks')} className="gap-2">
              <Plus className="w-4 h-4" /> Create Task
            </Button>
          </div>
        </div>

        {/* 4 Stat Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Team Interns"
            value={stats?.interns_count}
            subtext="Assigned under supervision"
            icon={Users}
          />
          <StatCard
            title="Active Projects"
            value={stats?.active_projects_count}
            subtext={`${stats?.completed_projects_count || 0} Completed`}
            icon={Briefcase}
          />
          <StatCard
            title="Total Tasks"
            value={totalTasks === 1 && !stats?.tasks_summary ? 0 : totalTasks}
            subtext={`${completedCount} Completed`}
            icon={CheckSquare}
          />
          <StatCard
            title="Pending Leaves"
            value={stats?.pending_leaves_count}
            subtext="Requires approval"
            icon={CalendarDays}
          />
        </div>

        {/* AI Performance Insights Card (Feature #2) */}
        {(aiInsights || aiLoading) && (
          <AIInsightsCard insights={aiInsights} loading={aiLoading} onRefresh={() => stats && fetchAiAnalytics(stats, interns)} />
        )}

        {/* AI Workload Forecast Card (Feature #7) */}
        {(aiWorkload || aiLoading) && (
          <AIWorkloadForecast forecast={aiWorkload} loading={aiLoading} />
        )}

        {/* Task Overview & Progress Bars */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <Card hover={false} className="flex flex-col gap-6">
              <h3 className="text-lg font-bold text-gray-900 border-b border-gray-200 pb-3">
                Team Task Overview
              </h3>

              {/* Progress Bars */}
              <div className="flex flex-col gap-4">
                <div>
                  <div className="flex justify-between text-sm font-semibold text-gray-700 mb-1">
                    <span>Completed Tasks</span>
                    <span>{completedPct}% ({completedCount})</span>
                  </div>
                  <div className="w-full bg-gray-200 h-3 rounded-full overflow-hidden">
                    <div
                      className="bg-success h-full transition-all duration-500"
                      style={{ width: `${completedPct}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-sm font-semibold text-gray-700 mb-1">
                    <span>In Progress Tasks</span>
                    <span>{inProgressPct}% ({inProgressCount})</span>
                  </div>
                  <div className="w-full bg-gray-200 h-3 rounded-full overflow-hidden">
                    <div
                      className="bg-royal-blue h-full transition-all duration-500"
                      style={{ width: `${inProgressPct}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-sm font-semibold text-gray-700 mb-1">
                    <span>Blocked / Action Required</span>
                    <span>{blockedCount} Tasks</span>
                  </div>
                  <div className="w-full bg-gray-200 h-3 rounded-full overflow-hidden">
                    <div
                      className="bg-danger h-full transition-all duration-500"
                      style={{ width: `${Math.min(100, (blockedCount / totalTasks) * 100)}%` }}
                    />
                  </div>
                </div>
              </div>
            </Card>
          </div>

          {/* Quick Actions, Attendance Summary & Team Interns */}
          <div className="flex flex-col gap-6">
            <Card hover={false} className="flex flex-col gap-4">
              <h3 className="text-lg font-bold text-gray-900 border-b border-gray-200 pb-3">
                Today's Team Attendance
              </h3>
              <div className="grid grid-cols-2 gap-4 text-center">
                <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
                  <span className="text-xs font-semibold text-gray-500">Present</span>
                  <span className="block text-xl font-bold text-success">
                    {stats?.attendance_today_summary?.present || 0}
                  </span>
                </div>
                <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
                  <span className="text-xs font-semibold text-gray-500">On Leave</span>
                  <span className="block text-xl font-bold text-warning">
                    {stats?.attendance_today_summary?.leave || 0}
                  </span>
                </div>
              </div>
            </Card>

            <Card hover={false} className="flex flex-col gap-3">
              <div className="flex items-center justify-between border-b border-gray-200 pb-3">
                <h3 className="text-base font-bold text-gray-900">Supervised Interns</h3>
                <button
                  onClick={() => navigate('/manager/interns')}
                  className="text-xs font-semibold text-royal-blue hover:underline"
                >
                  View All ({interns.length})
                </button>
              </div>

              {/* Quick Search Intern by Name / College */}
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-gray-400 absolute left-2.5 top-2.5" />
                <input
                  type="text"
                  placeholder="Search intern by name, role, college..."
                  value={internSearch}
                  onChange={(e) => setInternSearch(e.target.value)}
                  className="w-full pl-8 pr-3 py-1.5 text-xs border border-gray-200 rounded-lg focus:outline-none focus:ring-1 focus:ring-royal-blue bg-gray-50 focus:bg-white"
                />
              </div>

              {(() => {
                const filtered = interns.filter((i) => {
                  if (!internSearch.trim()) return true;
                  const term = internSearch.toLowerCase().trim();
                  const name = (i.user?.full_name || '').toLowerCase();
                  const email = (i.user?.email || '').toLowerCase();
                  const college = (i.college || '').toLowerCase();
                  const major = (i.major || '').toLowerCase();
                  return name.includes(term) || email.includes(term) || college.includes(term) || major.includes(term);
                });

                if (interns.length === 0) {
                  return <p className="text-xs text-gray-400 py-3 text-center">No interns enrolled yet.</p>;
                }

                if (filtered.length === 0) {
                  return <p className="text-xs text-gray-400 py-3 text-center">No matching intern "{internSearch}".</p>;
                }

                return (
                  <div className="flex flex-col gap-2.5 max-h-64 overflow-y-auto">
                    {filtered.slice(0, 6).map((i) => {
                      const name = i.user?.full_name || `Intern #${i.id}`;
                      const initials = name.split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase();
                      return (
                        <div
                          key={i.id}
                          onClick={() => navigate('/manager/interns')}
                          className="flex items-center justify-between p-2 rounded-lg hover:bg-gray-50 cursor-pointer transition-fast border border-gray-100"
                        >
                          <div className="flex items-center gap-2.5 min-w-0">
                            {i.avatar_url ? (
                              <img
                                src={i.avatar_url}
                                alt={name}
                                className="w-8 h-8 rounded-full object-cover border border-gray-200 shrink-0"
                              />
                            ) : (
                              <div className="w-8 h-8 rounded-full bg-blue-100 text-royal-blue font-bold text-xs flex items-center justify-center shrink-0">
                                {initials}
                              </div>
                            )}
                            <div className="min-w-0">
                              <span className="text-xs font-bold text-gray-900 block truncate">{name}</span>
                              <span className="text-[10px] text-gray-500 block truncate">{i.major || i.college || 'General'}</span>
                            </div>
                          </div>
                          <span
                            className={`w-2 h-2 rounded-full shrink-0 ${
                              !i.end_date || i.end_date >= new Date().toISOString().split('T')[0]
                                ? 'bg-emerald-500'
                                : 'bg-gray-400'
                            }`}
                            title={!i.end_date || i.end_date >= new Date().toISOString().split('T')[0] ? 'Active' : 'Ended'}
                          />
                        </div>
                      );
                    })}
                  </div>
                );
              })()}
            </Card>
          </div>
        </div>

        {/* AI Email Composer Modal (Feature #4) */}
        <AIEmailComposer
          isOpen={showEmailModal}
          onClose={() => setShowEmailModal(false)}
          initialData={{ recipient_name: "Rahul Sharma", project_or_task_name: "IMS Platform" }}
        />

        {/* 📹 1-on-1 Google Meet Sync Modal */}
        <ScheduleMeetingModal
          isOpen={showMeetingModal}
          onClose={() => setShowMeetingModal(false)}
          interns={interns}
        />
      </div>
    </DashboardLayout>
  );
};
