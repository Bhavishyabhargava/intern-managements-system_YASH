import React, { useState } from 'react';
import { Bell, Menu, User, LogOut, ChevronDown } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useNotifications } from '../../context/NotificationContext';
import { Avatar } from '../atoms/Avatar';
import { Badge } from '../atoms/Badge';

export const TopNavbar = ({ onToggleSidebar, activePageTitle = 'Dashboard' }) => {
  const { user, logout } = useAuth();
  const { unreadCount, notifications, markAsRead } = useNotifications();
  const [showDropdown, setShowDropdown] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);

  return (
    <header className="sticky top-0 z-40 w-full h-16 bg-white border-b border-gray-200 px-6 flex items-center justify-between shadow-xs">
      {/* Left: Menu toggle + Logo + Breadcrumbs */}
      <div className="flex items-center gap-4">
        <button
          onClick={onToggleSidebar}
          className="p-2 text-gray-600 hover:text-royal-blue rounded-md transition-fast focus:outline-none"
          aria-label="Toggle Sidebar"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div className="flex items-center gap-3">
          <span className="font-extrabold text-xl text-royal-blue tracking-tight">IMS</span>
          <span className="text-gray-300">/</span>
          <span className="text-sm font-semibold text-gray-700">{activePageTitle}</span>
        </div>
      </div>

      {/* Right: Notifications & User Menu */}
      <div className="flex items-center gap-4 relative">
        {/* Notifications Bell */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 text-gray-600 hover:text-royal-blue rounded-full hover:bg-gray-100 transition-fast relative focus:outline-none"
            aria-label="Notifications"
          >
            <Bell className="w-5 h-5" />
            {unreadCount > 0 && (
              <span className="absolute top-1 right-1 w-4 h-4 bg-danger text-white text-[10px] font-bold rounded-full flex items-center justify-center animate-pulse">
                {unreadCount}
              </span>
            )}
          </button>

          {/* Notifications Dropdown */}
          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 bg-white border border-gray-200 rounded-lg shadow-lg py-2 z-50 animate-fadeIn">
              <div className="px-4 py-2 border-b border-gray-200 flex items-center justify-between">
                <span className="font-bold text-sm text-gray-900">Notifications</span>
                <span className="text-xs text-gray-500">{unreadCount} unread</span>
              </div>
              <div className="max-h-64 overflow-y-auto divide-y divide-gray-100">
                {notifications.length === 0 ? (
                  <div className="px-4 py-6 text-center text-xs text-gray-400">No notifications</div>
                ) : (
                  notifications.map((n) => (
                    <div
                      key={n.id}
                      onClick={() => markAsRead(n.id)}
                      className={`p-3 text-xs cursor-pointer hover:bg-gray-50 transition-fast ${
                        !n.is_read ? 'bg-light-blue/30 font-medium' : 'text-gray-600'
                      }`}
                    >
                      <div className="font-bold text-gray-900 mb-1">{n.title}</div>
                      <div>{n.message}</div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* User Profile Menu */}
        <div className="relative">
          <button
            onClick={() => setShowDropdown(!showDropdown)}
            className="flex items-center gap-3 p-1 rounded-lg hover:bg-gray-50 transition-fast focus:outline-none"
          >
            <Avatar name={user?.full_name} size="sm" />
            <div className="hidden md:flex flex-col text-left">
              <span className="text-sm font-semibold text-gray-900 leading-tight">{user?.full_name}</span>
              <span className="text-xs text-gray-400 font-medium capitalize">{user?.role}</span>
            </div>
            <ChevronDown className="w-4 h-4 text-gray-400" />
          </button>

          {/* Dropdown Menu */}
          {showDropdown && (
            <div className="absolute right-0 mt-2 w-48 bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-50 animate-fadeIn">
              <div className="px-4 py-2 border-b border-gray-100">
                <p className="text-xs text-gray-400">Signed in as</p>
                <p className="text-sm font-bold text-gray-900 truncate">{user?.email}</p>
                <Badge variant={user?.role?.toLowerCase()} className="mt-1">
                  {user?.role}
                </Badge>
              </div>
              <button
                onClick={logout}
                className="w-full px-4 py-2 text-left text-sm text-danger hover:bg-gray-50 flex items-center gap-2 font-medium transition-fast"
              >
                <LogOut className="w-4 h-4" /> Sign Out
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
