import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { NotificationProvider } from './context/NotificationContext';
import { AppLaunchScreen } from './components/organisms/AppLaunchScreen';
import { LoginPage } from './pages/auth/LoginPage';
import { RegisterPage } from './pages/auth/RegisterPage';
import { AdminDashboardPage } from './pages/admin/AdminDashboardPage';
import { ManagersPage } from './pages/admin/ManagersPage';
import { AuditLogsPage } from './pages/admin/AuditLogsPage';
import { ManagerDashboardPage } from './pages/manager/ManagerDashboardPage';
import { InternsPage } from './pages/manager/InternsPage';
import { ProjectsPage } from './pages/manager/ProjectsPage';
import { TasksPage } from './pages/manager/TasksPage';
import { LeavesPage } from './pages/manager/LeavesPage';
import { ManagerSubmissionsPage } from './pages/manager/ManagerSubmissionsPage';
import { ManagerChatPage } from './pages/manager/ManagerChatPage';
import { ManagerDailyLogsPage } from './pages/manager/ManagerDailyLogsPage';
import { InternDashboardPage } from './pages/intern/InternDashboardPage';
import { InternDailyLogsPage } from './pages/intern/InternDailyLogsPage';
import { InternTasksPage } from './pages/intern/InternTasksPage';
import { InternAttendancePage } from './pages/intern/InternAttendancePage';
import { InternLeavesPage } from './pages/intern/InternLeavesPage';
import { InterviewPrepPage } from './pages/intern/InterviewPrepPage';
import { InternSubmissionsPage } from './pages/intern/InternSubmissionsPage';
import { SkillGapPage } from './pages/intern/SkillGapPage';
import { InternChatPage } from './pages/intern/InternChatPage';

// Protected Route Wrapper for Auth & Role Checks
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center font-bold text-royal-blue">
        Loading IMS Platform...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    if (user.role === 'ADMIN') return <Navigate to="/admin/dashboard" replace />;
    if (user.role === 'MANAGER') return <Navigate to="/manager/dashboard" replace />;
    return <Navigate to="/intern/dashboard" replace />;
  }

  return children;
};

export const App = () => {
  const [appReady, setAppReady] = useState(false);

  return (
    <Router>
      {!appReady && <AppLaunchScreen onComplete={() => setAppReady(true)} />}
      <AuthProvider>
        <NotificationProvider>
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Admin Routes */}
            <Route
              path="/admin/dashboard"
              element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AdminDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/managers"
              element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <ManagersPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/audit-logs"
              element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AuditLogsPage />
                </ProtectedRoute>
              }
            />

            {/* Manager Routes */}
            <Route
              path="/manager/dashboard"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <ManagerDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/interns"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <InternsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/chat"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <ManagerChatPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/daily-tasks"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <ManagerDailyLogsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/projects"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <ProjectsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/tasks"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <TasksPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/submissions"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <ManagerSubmissionsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager/leaves"
              element={
                <ProtectedRoute allowedRoles={['MANAGER']}>
                  <LeavesPage />
                </ProtectedRoute>
              }
            />

            {/* Intern Routes */}
            <Route
              path="/intern/dashboard"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/chat"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternChatPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/daily-tasks"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternDailyLogsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/tasks"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternTasksPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/submissions"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternSubmissionsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/attendance"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternAttendancePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/leaves"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InternLeavesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/interview-prep"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <InterviewPrepPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/intern/skill-gap"
              element={
                <ProtectedRoute allowedRoles={['INTERN']}>
                  <SkillGapPage />
                </ProtectedRoute>
              }
            />

            {/* Default Catch-All Redirect */}
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        </NotificationProvider>
      </AuthProvider>
    </Router>
  );
};

export default App;
