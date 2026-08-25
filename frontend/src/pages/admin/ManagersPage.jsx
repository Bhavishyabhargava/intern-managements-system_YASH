import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Modal } from '../../components/molecules/Modal';
import { FormField } from '../../components/molecules/FormField';
import { Input } from '../../components/atoms/Input';
import { Alert } from '../../components/molecules/Alert';
import { adminService } from '../../services/adminService';
import { Plus, UserCheck, UserX } from 'lucide-react';

export const ManagersPage = () => {
  const [managers, setManagers] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({ email: '', full_name: '', department: '', phone: '' });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchManagers = async () => {
    try {
      setLoading(true);
      const res = await adminService.listManagers({ page, page_size: 10, search });
      const items = res.data?.items || res.items || [];
      const totalCount = res.data?.total ?? res.total ?? 0;
      setManagers(items);
      setTotal(totalCount);
    } catch (err) {
      console.error('Failed to load managers list', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchManagers();
  }, [page, search]);

  const handleCreateManager = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await adminService.createManager(formData);
      setSuccess('Manager created successfully!');
      setShowModal(false);
      setFormData({ email: '', full_name: '', department: '', phone: '' });
      fetchManagers();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create manager');
    }
  };

  const handleToggleActivate = async (id, currentActive) => {
    try {
      if (currentActive) {
        await adminService.deactivateManager(id);
      } else {
        await adminService.activateManager(id);
      }
      fetchManagers();
    } catch (err) {
      alert('Action failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const columns = [
    {
      header: 'Manager Name',
      key: 'user.full_name',
      render: (r) => (
        <div className="flex flex-col">
          <span className="font-bold text-gray-900">{r.user?.full_name || `Manager #${r.id}`}</span>
          <span className="text-xs text-gray-400">{r.user?.email || ''}</span>
        </div>
      ),
    },
    { header: 'Department', key: 'department', render: (r) => r.department || 'General' },
    { header: 'Phone', key: 'phone', render: (r) => r.phone || 'N/A' },
    { header: 'Interns Count', key: 'intern_count', render: (r) => r.intern_count ?? 0 },
    {
      header: 'Status',
      key: 'user.is_active',
      render: (r) => (
        <Badge variant={r.user?.is_active ? 'success' : 'warning'}>
          {r.user?.is_active ? 'Active' : 'Inactive'}
        </Badge>
      ),
    },
    {
      header: 'Actions',
      key: 'actions',
      render: (r) => (
        <Button
          size="sm"
          variant={r.user?.is_active ? 'secondary' : 'primary'}
          onClick={() => handleToggleActivate(r.id, r.user?.is_active)}
          className="gap-1"
        >
          {r.user?.is_active ? (
            <>
              <UserX className="w-3.5 h-3.5 text-danger" /> Deactivate
            </>
          ) : (
            <>
              <UserCheck className="w-3.5 h-3.5" /> Activate
            </>
          )}
        </Button>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Managers Management">
      <div className="flex flex-col gap-6">
        {success && <Alert type="success" message={success} />}

        <DataTable
          columns={columns}
          data={managers}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchValue={search}
          onSearchChange={setSearch}
          searchPlaceholder="Search manager name, email or department..."
          loading={loading}
          actions={
            <Button variant="primary" onClick={() => setShowModal(true)} className="gap-2">
              <Plus className="w-4 h-4" /> Add Manager
            </Button>
          }
        />

        {/* Add Manager Modal */}
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title="Create New Manager Profile"
        >
          {error && <Alert type="error" message={error} />}
          <form onSubmit={handleCreateManager} className="flex flex-col gap-4">
            <FormField label="Full Name" required>
              <Input
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                placeholder="Sarah Miller"
                required
              />
            </FormField>
            <FormField label="Email Address" required>
              <Input
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="sarah@company.com"
                required
              />
            </FormField>
            <FormField label="Department">
              <Input
                value={formData.department}
                onChange={(e) => setFormData({ ...formData, department: e.target.value })}
                placeholder="Software Engineering"
              />
            </FormField>
            <FormField label="Phone Number">
              <Input
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                placeholder="+1-555-0199"
              />
            </FormField>
            <div className="flex items-center justify-end gap-3 mt-4">
              <Button variant="secondary" onClick={() => setShowModal(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save Manager
              </Button>
            </div>
          </form>
        </Modal>
      </div>
    </DashboardLayout>
  );
};
