import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { StatCard } from '../../components/molecules/StatCard';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Avatar } from '../../components/atoms/Avatar';
import { AISkillGapsCard } from '../../components/molecules/AISkillGapsCard';
import { ResumeSkillGapUploader } from '../../components/molecules/ResumeSkillGapUploader';
import { UpcomingMeetingBanner } from '../../components/molecules/UpcomingMeetingBanner';
import { useAuth } from '../../context/AuthContext';
import { useNotifications } from '../../context/NotificationContext';
import { internService } from '../../services/internService';
import {
  CheckSquare,
  Clock,
  CalendarDays,
  ArrowRight,
  CheckCircle2,
  Mail,
  Phone,
  Sparkles,
  FileText,
  UploadCloud,
  Video,
  Camera,
  User,
  Upload,
  Wifi,
  WifiOff,
} from 'lucide-react';

export const InternDashboardPage = () => {
  const { user } = useAuth();
  const { notifications, markAsRead } = useNotifications();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [skillGapData, setSkillGapData] = useState(() => {
    try {
      const cached = localStorage.getItem('intern_skill_gap_analysis');
      return cached ? JSON.parse(cached) : null;
    } catch (e) {
      return null;
    }
  });
  const [aiLoading, setAiLoading] = useState(false);
  const [showResumeModal, setShowResumeModal] = useState(false);
  const [resumeAnalyzed, setResumeAnalyzed] = useState(() => {
    return !!localStorage.getItem('intern_skill_gap_analysis');
  });
  const [dismissedMeetingId, setDismissedMeetingId] = useState(null);
  const [avatarUrl, setAvatarUrl] = useState('');
  const [uploadingAvatar, setUploadingAvatar] = useState(false);
  const [avatarMessage, setAvatarMessage] = useState('');
  const [wifiStatus, setWifiStatus] = useState({ is_office_network: false, network_ssid: 'Checking...' });

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [dashRes, tasksRes, profileRes, netRes] = await Promise.all([
          internService.getDashboard(),
          internService.listTasks({ page: 1, page_size: 5 }),
          internService.getProfile().catch(() => null),
          internService.getNetworkStatus().catch(() => null),
        ]);
        setStats(dashRes.data);
        setTasks(tasksRes.data?.items || []);
        if (profileRes?.data?.avatar_url) {
          setAvatarUrl(profileRes.data.avatar_url);
        }
        if (netRes?.data) {
          setWifiStatus(netRes.data);
        }
      } catch (err) {
        console.error('Failed to load intern dashboard', err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboardData();
  }, []);

  const handleAvatarUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.size > 3 * 1024 * 1024) {
      alert('Image size exceeds 3MB. Please choose a smaller image.');
      return;
    }

    const reader = new FileReader();
    reader.onloadend = async () => {
      const base64Data = reader.result;
      try {
        setUploadingAvatar(true);
        setAvatarMessage('');
        await internService.updateAvatar(base64Data);
        setAvatarUrl(base64Data);
        setAvatarMessage('✅ Profile photo updated! Your manager can now see your image.');
        setTimeout(() => setAvatarMessage(''), 4000);
      } catch (err) {
        alert('Failed to update avatar: ' + (err.response?.data?.message || err.message));
      } finally {
        setUploadingAvatar(false);
      }
    };
    reader.readAsDataURL(file);
  };

  // Find active 1-on-1 sync meeting notification
  const meetingNotification = notifications?.find(
    (n) =>
      n.id !== dismissedMeetingId &&
      (n.title?.includes('1-on-1 Sync') || n.message?.includes('https://meet.google.com/'))
  );

  let activeMeeting = null;
  if (meetingNotification) {
    const lines = meetingNotification.message?.split('\n') || [];
    const timeLine = lines.find((l) => l.includes('Time:')) || '';
    const linkLine = lines.find((l) => l.includes('Meet Link:')) || '';
    const agendaLine = lines.find((l) => l.includes('Agenda:')) || '';

    activeMeeting = {
      id: meetingNotification.id,
      title: meetingNotification.title?.replace('📹 1-on-1 Sync: ', '') || '1-on-1 Sync Meeting',
      scheduled_time: timeLine.replace('📅 Time:', '').trim() || 'Upcoming',
      meeting_link: linkLine.replace('🔗 Meet Link:', '').trim() || 'https://meet.google.com/new',
      agenda: agendaLine.replace('📝 Agenda:', '').trim(),
      manager_name: stats?.manager?.full_name || 'Supervising Manager',
    };
  }

  const handleResumeAnalysisComplete = (data) => {
    if (!data) return;
    const mapped = {
      readiness_percentage: data.readiness_percentage || 0,
      matching_skills: data.matched_skills || data.matching_skills || [],
      matched_skills: data.matched_skills || data.matching_skills || [],
      critical_missing_skills: data.critical_missing_skills || [],
      learning_roadmap: data.learning_roadmap || [],
      overall_recommendation: `Resume Analysis for ${data.target_role || 'Target Role'}: ${data.overall_recommendation || 'Skills extracted and verified.'}`,
      target_role: data.target_role,
    };
    setSkillGapData(mapped);
    setResumeAnalyzed(true);
    try {
      localStorage.setItem('intern_skill_gap_analysis', JSON.stringify(mapped));
    } catch (e) {
      console.error('Failed to cache skill gap data', e);
    }
  };

  const manager = stats?.manager;

  const initials = (user?.full_name || 'Intern')
    .split(' ')
    .map((n) => n[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();

  return (
    <DashboardLayout activePageTitle="My Dashboard">
      <div className="flex flex-col gap-6">
        {/* Active 1-on-1 Google Meet Sync Notification Banner */}
        {activeMeeting && (
          <UpcomingMeetingBanner
            meeting={activeMeeting}
            onDismiss={() => {
              markAsRead(activeMeeting.id);
              setDismissedMeetingId(activeMeeting.id);
            }}
          />
        )}

        {/* Welcome Greeting Banner with Profile Avatar Uploader */}
        <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-xs flex flex-col xl:flex-row items-start xl:items-center justify-between gap-6">
          <div className="flex items-center gap-4 min-w-0">
            {/* Avatar with live upload button */}
            <div className="relative group shrink-0">
              <div className="w-14 h-14 rounded-2xl overflow-hidden bg-gradient-to-tr from-blue-600 to-indigo-600 border-2 border-white shadow-sm flex items-center justify-center text-white font-extrabold text-lg">
                {avatarUrl ? (
                  <img
                    src={avatarUrl}
                    alt={user?.full_name || 'Intern Avatar'}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <span>{initials}</span>
                )}
              </div>
              <label
                className="absolute -bottom-1 -right-1 bg-royal-blue text-white p-1 rounded-lg shadow-sm cursor-pointer hover:bg-blue-700 transition-fast flex items-center justify-center border-2 border-white"
                title="Click to Upload Profile Photo"
              >
                <Camera className="w-3 h-3" />
                <input
                  type="file"
                  accept="image/png, image/jpeg, image/webp"
                  className="hidden"
                  onChange={handleAvatarUpload}
                  disabled={uploadingAvatar}
                />
              </label>
            </div>

            <div className="min-w-0">
              <div className="flex items-center gap-2.5 flex-wrap">
                <h1 className="text-xl sm:text-2xl font-extrabold text-gray-900 truncate">
                  Welcome back, {user?.full_name}! 👋
                </h1>
                <Badge variant="success" className="text-[10px] tracking-wide shrink-0">
                  Active Intern
                </Badge>
                {wifiStatus.is_office_network ? (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 text-[10px] font-bold border border-emerald-200">
                    <Wifi className="w-3 h-3 text-emerald-600" />
                    <span>WiFi: {wifiStatus.network_ssid || 'Yash.com'}</span>
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-50 text-red-700 text-[10px] font-bold border border-red-200">
                    <WifiOff className="w-3 h-3 text-red-600" />
                    <span>WiFi Not Connected</span>
                  </span>
                )}
              </div>
              <p className="text-xs sm:text-sm text-gray-500 mt-1 truncate max-w-xl">
                Track your assigned tasks, attendance check-in, and personalized AI learning roadmaps
              </p>
              {avatarMessage && (
                <span className="text-xs font-semibold text-emerald-600 mt-1 block animate-fade-in">
                  {avatarMessage}
                </span>
              )}
            </div>
          </div>

          {/* Action Buttons: Neatly aligned in one unified row */}
          <div className="flex items-center gap-2.5 flex-wrap sm:flex-nowrap shrink-0 w-full xl:w-auto justify-start xl:justify-end">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => navigate('/intern/submissions')}
              className="gap-2 border-indigo-200 text-indigo-700 hover:bg-indigo-50 font-semibold text-xs whitespace-nowrap py-2"
            >
              <UploadCloud className="w-4 h-4 text-indigo-600 shrink-0" />
              <span>Upload Project ZIP</span>
            </Button>
            <Button
              variant="primary"
              size="sm"
              onClick={() => navigate('/intern/attendance')}
              className="gap-2 font-semibold text-xs whitespace-nowrap py-2 shadow-xs"
            >
              <Clock className="w-4 h-4 shrink-0" />
              <span>Mark Daily Attendance</span>
            </Button>
          </div>
        </div>

        {/* Stat Cards for Personal Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Assigned Tasks"
            value={stats?.assigned_tasks_count}
            subtext={`${stats?.completed_tasks_count || 0} Completed`}
            icon={CheckSquare}
          />
          <StatCard
            title="Overall Task Progress"
            value={`${Math.round(stats?.overall_task_progress_percentage || 0)}%`}
            subtext="Across all assigned tasks"
            icon={CheckCircle2}
          />
          <StatCard
            title="Attendance Status"
            value={
              stats?.today_attendance_status === 'PRESENT'
                ? 'Present'
                : stats?.today_attendance_status === 'LEAVE'
                  ? 'On Leave'
                  : 'Not Checked In'
            }
            subtext="Today's live status"
            icon={Clock}
          />
          <StatCard
            title="Monthly Attendance"
            value={`${stats?.attendance_monthly_percentage || 0}%`}
            subtext="This current month"
            icon={CalendarDays}
          />
        </div>

        {/* AI Skill Gap Analyzer & Roadmap Section */}
        <div className="grid grid-cols-1 gap-6">
          <AISkillGapsCard
            skillGapData={skillGapData}
            loading={aiLoading}
            onTriggerAnalysis={() => setShowResumeModal(true)}
          />
        </div>

        {/* Main 2-Column Split: Assigned Tasks vs Supervising Manager Info */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Active Tasks List (Left 2 Cols) */}
          <div className="lg:col-span-2 flex flex-col gap-6">
            <Card hover={false} className="flex flex-col gap-4">
              <div className="flex items-center justify-between border-b border-gray-200 pb-3">
                <h3 className="text-lg font-bold text-gray-900">Assigned Tasks</h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => navigate('/intern/tasks')}
                  className="text-royal-blue"
                >
                  View All Tasks <ArrowRight className="w-4 h-4 ml-1" />
                </Button>
              </div>

              {tasks.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <CheckSquare className="w-10 h-10 mx-auto text-gray-400 mb-2" />
                  <p className="font-semibold text-sm">No tasks assigned yet</p>
                  <p className="text-xs text-gray-400 mt-1">
                    Your manager will assign your upcoming sprint tasks soon.
                  </p>
                </div>
              ) : (
                <div className="flex flex-col gap-3">
                  {tasks.map((task) => (
                    <div
                      key={task.id}
                      onClick={() => navigate(`/intern/tasks`)}
                      className="p-4 border border-gray-200 rounded-xl hover:border-royal-blue/40 transition-fast cursor-pointer flex items-center justify-between gap-4 bg-gray-50/50"
                    >
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="font-bold text-sm text-gray-900 truncate">
                            {task.title}
                          </span>
                          <Badge
                            variant={
                              task.status === 'COMPLETED'
                                ? 'success'
                                : task.status === 'IN_PROGRESS'
                                  ? 'info'
                                  : task.status === 'BLOCKED'
                                    ? 'danger'
                                    : 'warning'
                            }
                          >
                            {task.status}
                          </Badge>
                        </div>
                        <div className="w-full bg-gray-200 h-2 rounded-full overflow-hidden mt-2">
                          <div
                            className="bg-royal-blue h-full transition-all duration-300"
                            style={{ width: `${task.progress_percentage || 0}%` }}
                          />
                        </div>
                      </div>
                      <span className="text-xs font-bold text-gray-600 shrink-0">
                        {task.progress_percentage || 0}%
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>

          {/* Manager Contact Card (Right 1 Col) */}
          <div className="flex flex-col gap-6">
            <Card hover={false} className="flex flex-col gap-4">
              <h3 className="text-lg font-bold text-gray-900 border-b border-gray-200 pb-3">
                Supervising Manager
              </h3>

              {manager ? (
                <div className="flex flex-col gap-4">
                  <div className="flex items-center gap-3">
                    <Avatar name={manager.full_name} size="md" />
                    <div>
                      <span className="font-bold text-gray-900 block">{manager.full_name}</span>
                      <span className="text-xs text-gray-500">{manager.department || 'Department Manager'}</span>
                    </div>
                  </div>

                  <div className="flex flex-col gap-2 pt-2 border-t border-gray-100">
                    <div className="flex items-center gap-2 text-xs text-gray-600">
                      <Mail className="w-4 h-4 text-royal-blue shrink-0" />
                      <span className="truncate">{manager.email}</span>
                    </div>
                    {manager.phone && (
                      <div className="flex items-center gap-2 text-xs text-gray-600">
                        <Phone className="w-4 h-4 text-royal-blue shrink-0" />
                        <span>{manager.phone}</span>
                      </div>
                    )}
                  </div>

                  <Button
                    variant="secondary"
                    onClick={() => (window.location.href = `mailto:${manager.email}`)}
                    className="w-full gap-2 text-xs mt-2"
                  >
                    <Mail className="w-3.5 h-3.5" /> Email Manager
                  </Button>
                </div>
              ) : (
                <div className="text-center py-6 text-gray-400 text-xs">
                  No supervising manager assigned yet.
                </div>
              )}
            </Card>
          </div>
        </div>

        {/* Resume Uploader Modal for Skill Gap Analysis */}
        <ResumeSkillGapUploader
          isOpen={showResumeModal}
          onClose={() => setShowResumeModal(false)}
          onAnalysisComplete={handleResumeAnalysisComplete}
        />
      </div>
    </DashboardLayout>
  );
};
