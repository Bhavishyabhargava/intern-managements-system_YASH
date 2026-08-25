import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import {
  LayoutDashboard,
  Users,
  Briefcase,
  CheckSquare,
  Clock,
  CalendarDays,
  ShieldCheck,
  Trophy,
  FolderArchive,
  UploadCloud,
  FileCheck,
  Sparkles,
  MessageSquare,
  CalendarCheck,
} from 'lucide-react';
import { clsx } from 'clsx';

export const Sidebar = ({ isCollapsed }) => {
  const { user } = useAuth();
  const role = user?.role;

  // Define navigation items per role
  const navItems = {
    ADMIN: [
      { path: '/admin/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { path: '/admin/managers', label: 'Managers', icon: Users },
      { path: '/admin/audit-logs', label: 'Audit Logs', icon: ShieldCheck },
    ],
    MANAGER: [
      { path: '/manager/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { path: '/manager/interns', label: 'My Interns', icon: Users },
      { path: '/manager/chat', label: '1-on-1 Chat', icon: MessageSquare },
      { path: '/manager/daily-tasks', label: 'Daily Task Reviews', icon: CalendarCheck },
      { path: '/manager/projects', label: 'Projects', icon: Briefcase },
      { path: '/manager/tasks', label: 'Tasks', icon: CheckSquare },
      { path: '/manager/submissions', label: 'Project Submissions', icon: FolderArchive },
      { path: '/manager/leaves', label: 'Leave Requests', icon: CalendarDays },
    ],
    INTERN: [
      { path: '/intern/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { path: '/intern/chat', label: 'Manager Chat', icon: MessageSquare },
      { path: '/intern/daily-tasks', label: 'Daily Task Logs', icon: CalendarCheck },
      { path: '/intern/tasks', label: 'My Tasks', icon: CheckSquare },
      { path: '/intern/submissions', label: 'Project Uploads', icon: UploadCloud },
      { path: '/intern/attendance', label: 'Attendance', icon: Clock },
      { path: '/intern/leaves', label: 'My Leaves', icon: CalendarDays },
      { path: '/intern/skill-gap', label: 'AI Skill Gap', icon: Sparkles },
      { path: '/intern/interview-prep', label: 'AI Interview Prep', icon: Trophy },
    ],
  };

  const currentNav = navItems[role] || [];

  return (
    <aside
      className={clsx(
        'bg-white border-r border-gray-200 h-[calc(100vh-64px)] sticky top-16 transition-all duration-300 z-30 flex flex-col justify-between',
        isCollapsed ? 'w-20' : 'w-64'
      )}
    >
      <div className="py-4">
        <div className="px-4 mb-2 text-xs font-bold text-gray-400 uppercase tracking-wider">
          {!isCollapsed && 'Navigation Menu'}
        </div>
        <nav className="flex flex-col gap-1">
          {currentNav.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  clsx(
                    'flex items-center gap-3 px-4 py-3 text-sm font-semibold transition-fast cursor-pointer',
                    isActive
                      ? 'bg-light-blue text-royal-blue border-l-4 border-royal-blue'
                      : 'text-gray-700 hover:bg-gray-50 hover:text-royal-blue'
                  )
                }
              >
                <Icon className="w-5 h-5 shrink-0 text-royal-blue" />
                {!isCollapsed && <span>{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>
      </div>

      {!isCollapsed && (
        <div className="p-4 border-t border-gray-200 bg-gray-50 text-xs text-gray-400 text-center font-medium">
          IMS Platform v1.0 • Royal Blue
        </div>
      )}
    </aside>
  );
};
