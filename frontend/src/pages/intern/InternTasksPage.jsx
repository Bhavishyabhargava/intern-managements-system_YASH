import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Modal } from '../../components/molecules/Modal';
import { FormField } from '../../components/molecules/FormField';
import { Select } from '../../components/atoms/Select';
import { Alert } from '../../components/molecules/Alert';
import { internService } from '../../services/internService';
import { Sliders } from 'lucide-react';

export const InternTasksPage = () => {
  const [tasks, setTasks] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('IN_PROGRESS');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const res = await internService.listTasks({ page, page_size: 10 });
      setTasks(res.data?.items || []);
      setTotal(res.data?.total || 0);
    } catch (err) {
      console.error('Failed to fetch tasks', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, [page]);

  const openUpdateModal = (task) => {
    setSelectedTask(task);
    setProgress(task.progress || 0);
    setStatus(task.status || 'IN_PROGRESS');
    setShowModal(true);
  };

  const handleUpdateProgress = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await internService.updateTaskProgress(selectedTask.id, {
        progress: parseInt(progress),
        status: status,
      });
      setSuccess('Task progress updated successfully!');
      setShowModal(false);
      fetchTasks();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update progress');
    }
  };

  const columns = [
    {
      header: 'Task Title',
      key: 'title',
      render: (r) => (
        <div className="flex flex-col">
          <span className="font-bold text-gray-900">{r.title}</span>
          <span className="text-xs text-gray-400">{r.description || 'No description'}</span>
        </div>
      ),
    },
    {
      header: 'Priority',
      key: 'priority',
      render: (r) => (
        <Badge
          variant={r.priority === 'HIGH' ? 'danger' : r.priority === 'MEDIUM' ? 'warning' : 'info'}
        >
          {r.priority}
        </Badge>
      ),
    },
    {
      header: 'Progress %',
      key: 'progress',
      render: (r) => (
        <div className="flex items-center gap-3 w-40">
          <div className="w-full bg-gray-200 h-2 rounded-full overflow-hidden">
            <div
              className={`h-full ${r.progress === 100 ? 'bg-success' : 'bg-royal-blue'}`}
              style={{ width: `${r.progress}%` }}
            />
          </div>
          <span className="text-xs font-bold text-gray-700">{r.progress}%</span>
        </div>
      ),
    },
    {
      header: 'Status',
      key: 'status',
      render: (r) => (
        <Badge
          variant={
            r.status === 'COMPLETED'
              ? 'success'
              : r.status === 'IN_PROGRESS'
              ? 'info'
              : r.status === 'BLOCKED'
              ? 'danger'
              : 'intern'
          }
        >
          {r.status}
        </Badge>
      ),
    },
    {
      header: 'Deadline',
      key: 'deadline',
      render: (r) => (r.deadline ? new Date(r.deadline).toLocaleDateString() : 'N/A'),
    },
    {
      header: 'Action',
      key: 'actions',
      render: (r) => (
        <Button size="sm" variant="secondary" onClick={() => openUpdateModal(r)} className="gap-1">
          <Sliders className="w-3.5 h-3.5" /> Update Progress
        </Button>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="My Tasks">
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Assigned Tasks</h1>
          <p className="text-sm text-gray-500">Update work progress percentage & completion status</p>
        </div>

        {success && <Alert type="success" message={success} />}

        <DataTable
          columns={columns}
          data={tasks}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchPlaceholder="Search my tasks..."
          loading={loading}
        />

        {/* Update Progress Modal */}
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={`Update Progress: ${selectedTask?.title}`}
        >
          {error && <Alert type="error" message={error} />}
          <form onSubmit={handleUpdateProgress} className="flex flex-col gap-4">
            <FormField label={`Progress Percentage: ${progress}%`} required>
              <input
                type="range"
                min={selectedTask?.progress || 0}
                max="100"
                value={progress}
                onChange={(e) => setProgress(e.target.value)}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-royal-blue"
              />
              <span className="text-xs text-gray-400">
                Rule: Task progress cannot decrease below current ({selectedTask?.progress}%).
              </span>
            </FormField>

            <FormField label="Status" required>
              <Select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                options={[
                  { label: 'Todo', value: 'TODO' },
                  { label: 'In Progress', value: 'IN_PROGRESS' },
                  { label: 'Blocked', value: 'BLOCKED' },
                  { label: 'Completed (100%)', value: 'COMPLETED' },
                ]}
              />
            </FormField>

            <div className="flex items-center justify-end gap-3 mt-4">
              <Button variant="secondary" onClick={() => setShowModal(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save Progress
              </Button>
            </div>
          </form>
        </Modal>
      </div>
    </DashboardLayout>
  );
};
