import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Badge } from '../../components/atoms/Badge';
import { adminService } from '../../services/adminService';

export const AuditLogsPage = () => {
  const [logs, setLogs] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        setLoading(true);
        const res = await adminService.getAuditLogs({ page, page_size: 10, action: search || undefined });
        setLogs(res.data?.items || []);
        setTotal(res.data?.total || 0);
      } catch (err) {
        console.error('Failed to fetch audit logs', err);
      } finally {
        setLoading(false);
      }
    };
    fetchLogs();
  }, [page, search]);

  const columns = [
    { header: 'ID', key: 'id', render: (r) => `#${r.id}` },
    {
      header: 'Action',
      key: 'action',
      render: (r) => <Badge variant="info">{r.action}</Badge>,
    },
    { header: 'Entity Type', key: 'entity_type', render: (r) => r.entity_type || 'SYSTEM' },
    { header: 'Target ID', key: 'entity_id', render: (r) => (r.entity_id ? `#${r.entity_id}` : 'N/A') },
    { header: 'User ID', key: 'user_id', render: (r) => (r.user_id ? `User #${r.user_id}` : 'System') },
    {
      header: 'Timestamp',
      key: 'created_at',
      render: (r) => new Date(r.created_at).toLocaleString(),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Audit Trail Logs">
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Platform Audit Trail</h1>
          <p className="text-sm text-gray-500">Security audit records and system activity events</p>
        </div>

        <DataTable
          columns={columns}
          data={logs}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchValue={search}
          onSearchChange={setSearch}
          searchPlaceholder="Filter by action name (e.g. USER_LOGIN)..."
          loading={loading}
        />
      </div>
    </DashboardLayout>
  );
};
