import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Modal } from '../../components/molecules/Modal';
import { FormField } from '../../components/molecules/FormField';
import { Input } from '../../components/atoms/Input';
import { Alert } from '../../components/molecules/Alert';
import { internService } from '../../services/internService';
import { Plus } from 'lucide-react';

export const InternLeavesPage = () => {
  const [leaves, setLeaves] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({ start_date: '', end_date: '', reason: '' });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchLeaves = async () => {
    try {
      setLoading(true);
      const res = await internService.listLeaves({ page, page_size: 10 });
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

  const handleApplyLeave = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await internService.applyLeave(formData);
      setSuccess('Leave application submitted successfully!');
      setShowModal(false);
      setFormData({ start_date: '', end_date: '', reason: '' });
      fetchLeaves();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to apply leave');
    }
  };

  const columns = [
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
      header: 'Submitted Date',
      key: 'created_at',
      render: (r) => new Date(r.created_at).toLocaleDateString(),
    },
  ];

  return (
    <DashboardLayout activePageTitle="My Leaves">
      <div className="flex flex-col gap-6">
        {success && <Alert type="success" message={success} />}

        <DataTable
          columns={columns}
          data={leaves}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchPlaceholder="Search my leaves..."
          loading={loading}
          actions={
            <Button variant="primary" onClick={() => setShowModal(true)} className="gap-2">
              <Plus className="w-4 h-4" /> Apply for Leave
            </Button>
          }
        />

        {/* Apply Leave Modal */}
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title="Submit Leave Application"
        >
          {error && <Alert type="error" message={error} />}
          <form onSubmit={handleApplyLeave} className="flex flex-col gap-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField label="Start Date" required>
                <Input
                  type="date"
                  value={formData.start_date}
                  onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
                  required
                />
              </FormField>
              <FormField label="End Date" required>
                <Input
                  type="date"
                  value={formData.end_date}
                  onChange={(e) => setFormData({ ...formData, end_date: e.target.value })}
                  required
                />
              </FormField>
            </div>
            <FormField label="Reason for Leave" required>
              <Input
                value={formData.reason}
                onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                placeholder="Brief explanation..."
                required
              />
            </FormField>
            <div className="flex items-center justify-end gap-3 mt-4">
              <Button variant="secondary" onClick={() => setShowModal(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Submit Application
              </Button>
            </div>
          </form>
        </Modal>
      </div>
    </DashboardLayout>
  );
};
