import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Modal } from '../../components/molecules/Modal';
import { FormField } from '../../components/molecules/FormField';
import { Input } from '../../components/atoms/Input';
import { Select } from '../../components/atoms/Select';
import { Alert } from '../../components/molecules/Alert';
import { managerService } from '../../services/managerService';
import { aiService } from '../../services/aiService';
import { AITaskDifficultyBadge } from '../../components/molecules/AITaskDifficultyBadge';
import { Plus, Sparkles } from 'lucide-react';

export const TasksPage = () => {
  const [tasks, setTasks] = useState([]);
  const [projects, setProjects] = useState([]);
  const [interns, setInterns] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    project_id: '',
    intern_id: '',
    title: '',
    description: '',
    priority: 'MEDIUM',
    deadline: '',
  });
  const [aiPrediction, setAiPrediction] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchData = async () => {
    try {
      setLoading(true);
      const [tasksRes, projRes, intRes] = await Promise.all([
        managerService.listTasks({ page, page_size: 10 }),
        managerService.listProjects({ page_size: 100 }),
        managerService.listInterns({ page_size: 100 }),
      ]);
      setTasks(tasksRes.data?.items || []);
      setTotal(tasksRes.data?.total || 0);
      setProjects(projRes.data?.items || []);
      setInterns(intRes.data?.items || []);
    } catch (err) {
      console.error('Failed to fetch tasks', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [page]);

  const handlePredictDifficulty = async () => {
    if (!formData.title) return;
    try {
      setAiLoading(true);
      const res = await aiService.predictTaskDifficulty({
        title: formData.title,
        description: formData.description,
      });
      if (res.data) {
        setAiPrediction(res.data);
        if (res.data.complexity === 'HARD' || res.data.complexity === 'EXPERT') {
          setFormData((prev) => ({ ...prev, priority: 'HIGH' }));
        } else if (res.data.complexity === 'EASY') {
          setFormData((prev) => ({ ...prev, priority: 'LOW' }));
        }
      }
    } catch (err) {
      console.error('Failed to predict task difficulty', err);
    } finally {
      setAiLoading(false);
    }
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await managerService.createTask({
        ...formData,
        project_id: parseInt(formData.project_id),
        intern_id: parseInt(formData.intern_id),
        deadline: formData.deadline ? new Date(formData.deadline).toISOString() : null,
      });
      setSuccess('Task created and assigned successfully!');
      setShowModal(false);
      setFormData({ project_id: '', intern_id: '', title: '', description: '', priority: 'MEDIUM', deadline: '' });
      setAiPrediction(null);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create task');
    }
  };

  const columns = [
    {
      header: 'Task Title',
      key: 'title',
      render: (r) => (
        <div className="flex flex-col">
          <span className="font-bold text-gray-900">{r.title}</span>
          <span className="text-xs text-gray-400">{r.description || 'No details'}</span>
        </div>
      ),
    },
    {
      header: 'Assigned Intern',
      key: 'intern_id',
      render: (r) => (
        <span className="font-medium text-gray-700">
          {r.intern?.user?.full_name || (r.intern_id ? `Intern #${r.intern_id}` : 'Unassigned')}
        </span>
      ),
    },
    {
      header: 'Priority',
      key: 'priority',
      render: (r) => (
        <Badge
          variant={
            r.priority === 'HIGH' ? 'danger' : r.priority === 'MEDIUM' ? 'warning' : 'info'
          }
        >
          {r.priority}
        </Badge>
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
              : 'neutral'
          }
        >
          {r.status} ({r.progress}%)
        </Badge>
      ),
    },
    {
      header: 'Deadline',
      key: 'deadline',
      render: (r) => (
        <span className="text-xs text-gray-500">
          {r.deadline ? new Date(r.deadline).toLocaleDateString() : 'None'}
        </span>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Tasks Management">
      <div className="flex flex-col gap-6">
        {success && <Alert type="success" message={success} />}

        {(() => {
          const filteredTasks = tasks.filter((t) => {
            if (!searchTerm.trim()) return true;
            const term = searchTerm.toLowerCase().trim();
            const title = (t.title || '').toLowerCase();
            const desc = (t.description || '').toLowerCase();
            const priority = (t.priority || '').toLowerCase();
            const status = (t.status || '').toLowerCase();
            const internName = (t.intern?.user?.full_name || '').toLowerCase();
            const projName = (t.project?.name || '').toLowerCase();
            return (
              title.includes(term) ||
              desc.includes(term) ||
              priority.includes(term) ||
              status.includes(term) ||
              internName.includes(term) ||
              projName.includes(term)
            );
          });

          return (
            <DataTable
              columns={columns}
              data={filteredTasks}
              total={searchTerm.trim() ? filteredTasks.length : total}
              page={page}
              pageSize={10}
              onPageChange={setPage}
              searchValue={searchTerm}
              onSearchChange={setSearchTerm}
              searchPlaceholder="Search tasks by title, assigned intern, project, status..."
              loading={loading}
              actions={
                <Button variant="primary" onClick={() => setShowModal(true)} className="gap-2">
                  <Plus className="w-4 h-4" /> Assign New Task
                </Button>
              }
            />
          );
        })()}

        {/* Task Creation Modal */}
        <Modal
          isOpen={showModal}
          onClose={() => {
            setShowModal(false);
            setAiPrediction(null);
          }}
          title="Create & Assign Task"
        >
          {error && <Alert type="error" message={error} />}
          <form onSubmit={handleCreateTask} className="flex flex-col gap-4">
            <FormField label="Task Title" required>
              <div className="flex gap-2">
                <Input
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  placeholder="Implement JWT Auth Middleware"
                  required
                />
                <Button
                  type="button"
                  variant="secondary"
                  onClick={handlePredictDifficulty}
                  disabled={!formData.title || aiLoading}
                  className="shrink-0 gap-1.5 text-xs text-primary border-primary/30 hover:bg-blue-50"
                  title="Predict task complexity and estimated hours using AI"
                >
                  <Sparkles className="w-3.5 h-3.5" /> AI Estimate
                </Button>
              </div>
            </FormField>

            <FormField label="Description">
              <Input
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Detailed task requirements and specifications..."
              />
            </FormField>

            {/* AI Prediction Assessment Badge */}
            {(aiPrediction || aiLoading) && (
              <AITaskDifficultyBadge prediction={aiPrediction} loading={aiLoading} />
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField label="Target Project" required>
                <Select
                  value={formData.project_id}
                  onChange={(e) => setFormData({ ...formData, project_id: e.target.value })}
                  required
                >
                  <option value="">Select Project</option>
                  {projects.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}
                    </option>
                  ))}
                </Select>
              </FormField>
              <FormField label="Assign Intern" required>
                <Select
                  value={formData.intern_id}
                  onChange={(e) => setFormData({ ...formData, intern_id: e.target.value })}
                  required
                >
                  <option value="">Select Intern</option>
                  {interns.map((i) => (
                    <option key={i.id} value={i.id}>
                      {i.user?.full_name} ({i.user?.email})
                    </option>
                  ))}
                </Select>
              </FormField>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField label="Priority" required>
                <Select
                  value={formData.priority}
                  onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                  options={[
                    { label: 'Low', value: 'LOW' },
                    { label: 'Medium', value: 'MEDIUM' },
                    { label: 'High', value: 'HIGH' },
                  ]}
                />
              </FormField>
              <FormField label="Deadline Date">
                <Input
                  type="date"
                  value={formData.deadline}
                  onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
                />
              </FormField>
            </div>

            <div className="flex items-center justify-end gap-3 mt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setShowModal(false);
                  setAiPrediction(null);
                }}
              >
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Create & Assign
              </Button>
            </div>
          </form>
        </Modal>
      </div>
    </DashboardLayout>
  );
};
