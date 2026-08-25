import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Alert } from '../../components/molecules/Alert';
import { managerService } from '../../services/managerService';
import { CheckCircle2, XCircle } from 'lucide-react';

export const LeavesPage = () => {
  const [leaves, setLeaves] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [success, setSuccess] = useState('');

  const fetchLeaves = async () => {
    try {
      setLoading(true);
      const res = await managerService.listLeaves({ page, page_size: 10 });
      setLeaves(res.data?.items || []);
      setTotal(res.data?.total || 0);
    } catch (err) {
      console.error('Failed to fetch leaves', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeaves();
  }, [page]);

  const handleProcess = async (id, status) => {
    setSuccess('');
    try {
      await managerService.processLeave(id, status);
      setSuccess(`Leave request ${status.toLowerCase()} successfully!`);
      fetchLeaves();
    } catch (err) {
      alert('Action failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const columns = [
    {
      header: 'Intern Name',
      key: 'intern',
      render: (r) => (
        <div className="flex flex-col">
          <span className="font-bold text-gray-900">{r.intern?.user?.full_name || `Intern #${r.intern_id}`}</span>
          <span className="text-xs text-gray-400">{r.intern?.user?.email}</span>
        </div>
      ),
    },
    { header: 'Start Date', key: 'start_date', render: (r) => r.start_date },
    { header: 'End Date', key: 'end_date', render: (r) => r.end_date },
    { header: 'Reason', key: 'reason', render: (r) => r.reason || 'N/A' },
    {
      header: 'Status',
      key: 'status',
      render: (r) => (
        <Badge
          variant={
            r.status === 'APPROVED' ? 'success' : r.status === 'REJECTED' ? 'danger' : 'warning'
          }
        >
          {r.status}
        </Badge>
      ),
    },
    {
      header: 'Actions',
      key: 'actions',
      render: (r) =>
        r.status === 'PENDING' ? (
          <div className="flex items-center gap-2">
            <Button size="sm" variant="primary" onClick={() => handleProcess(r.id, 'APPROVED')} className="gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" /> Approve
            </Button>
            <Button size="sm" variant="danger" onClick={() => handleProcess(r.id, 'REJECTED')} className="gap-1">
              <XCircle className="w-3.5 h-3.5" /> Reject
            </Button>
          </div>
        ) : (
          <span className="text-xs text-gray-400 font-medium">Processed</span>
        ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Team Leave Applications">
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Leave Requests</h1>
          <p className="text-sm text-gray-500">Approve or reject leave applications submitted by assigned interns</p>
        </div>

        {success && <Alert type="success" message={success} />}

        <DataTable
          columns={columns}
          data={leaves}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchPlaceholder="Search leaves..."
          loading={loading}
        />
      </div>
    </DashboardLayout>
  );
};
