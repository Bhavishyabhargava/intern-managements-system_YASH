import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { StatCard } from '../../components/molecules/StatCard';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { adminService } from '../../services/adminService';
import { Users, UserCheck, Briefcase, CheckSquare, ShieldCheck, Plus } from 'lucide-react';

export const AdminDashboardPage = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [dashRes, auditRes] = await Promise.all([
          adminService.getDashboard(),
          adminService.getAuditLogs({ page: 1, page_size: 5 }),
        ]);
        setStats(dashRes.data);
        setAuditLogs(auditRes.data?.items || []);
      } catch (err) {
        console.error('Failed to load admin dashboard data', err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  return (
    <DashboardLayout activePageTitle="Admin Dashboard">
      <div className="flex flex-col gap-8">
        {/* Header Title */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">System Dashboard</h1>
            <p className="text-sm text-gray-500">Platform administration metrics & activity overview</p>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="primary" onClick={() => navigate('/admin/managers')} className="gap-2">
              <Plus className="w-4 h-4" /> Create Manager
            </Button>
          </div>
        </div>

        {/* 4 Stat Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Total Managers"
            value={stats?.total_managers}
            subtext={`${stats?.active_managers || 0} Active / ${stats?.inactive_managers || 0} Inactive`}
            icon={Users}
          />
          <StatCard
            title="Active Managers"
            value={stats?.active_managers}
            subtext="Approved & authorized"
            icon={UserCheck}
          />
          <StatCard
            title="Total Interns"
            value={stats?.total_interns}
            subtext="Enrolled across team"
            icon={Users}
          />
          <StatCard
            title="Total Projects"
            value={stats?.total_projects}
            subtext={`${stats?.active_projects || 0} Active / ${stats?.completed_projects || 0} Done`}
            icon={Briefcase}
          />
        </div>

        {/* Two Column Layout: Recent Activity + Quick Actions */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Recent Activity Feed (2 Cols) */}
          <div className="lg:col-span-2">
            <Card hover={false} className="flex flex-col gap-4">
              <div className="flex items-center justify-between border-b border-gray-200 pb-3">
                <h3 className="text-lg font-bold text-gray-900 flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-royal-blue" /> Recent System Activity
                </h3>
                <Button variant="tertiary" onClick={() => navigate('/admin/audit-logs')} size="sm">
                  View All Logs
                </Button>
              </div>

              <div className="divide-y divide-gray-100">
                {auditLogs.length === 0 ? (
                  <div className="py-8 text-center text-sm text-gray-400">No activity logged yet</div>
                ) : (
                  auditLogs.map((log) => (
                    <div key={log.id} className="py-3 flex items-center justify-between text-sm">
                      <div className="flex flex-col">
                        <span className="font-semibold text-gray-900">{log.action}</span>
                        <span className="text-xs text-gray-500">
                          {log.entity_type} {log.entity_id ? `#${log.entity_id}` : ''}
                        </span>
                      </div>
                      <span className="text-xs text-gray-400">
                        {new Date(log.created_at).toLocaleString()}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>

          {/* Quick Actions & Platform Info (1 Col) */}
          <div className="flex flex-col gap-6">
            <Card hover={false} className="flex flex-col gap-4">
              <h3 className="text-lg font-bold text-gray-900 border-b border-gray-200 pb-3">
                Quick Actions
              </h3>
              <div className="flex flex-col gap-3">
                <Button variant="secondary" onClick={() => navigate('/admin/managers')} fullWidth className="justify-start">
                  Manage & Approve Managers
                </Button>
                <Button variant="secondary" onClick={() => navigate('/admin/audit-logs')} fullWidth className="justify-start">
                  Inspect Audit Trail
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};
