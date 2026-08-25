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
import { AITeamSuggestion } from '../../components/molecules/AITeamSuggestion';
import { managerService } from '../../services/managerService';
import { Plus, Trash2, Edit, Users2, Sparkles } from 'lucide-react';

export const ProjectsPage = () => {
  const [projects, setProjects] = useState([]);
  const [interns, setInterns] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showTeamModal, setShowTeamModal] = useState(false);
  const [formData, setFormData] = useState({ name: '', description: '', status: 'ACTIVE' });
  const [editingId, setEditingId] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchProjects = async () => {
    try {
      setLoading(true);
      const [projRes, intRes] = await Promise.all([
        managerService.listProjects({ page, page_size: 10 }),
        managerService.listInterns({ page_size: 100 }),
      ]);
      setProjects(projRes.data?.items || []);
      setTotal(projRes.data?.total || 0);
      setInterns(intRes.data?.items || []);
    } catch (err) {
      console.error('Failed to fetch projects', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProjects();
  }, [page]);

  const handleSaveProject = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      if (editingId) {
        await managerService.updateProject(editingId, formData);
        setSuccess('Project updated successfully!');
      } else {
        await managerService.createProject(formData);
        setSuccess('Project created successfully!');
      }
      setShowModal(false);
      setEditingId(null);
      setFormData({ name: '', description: '', status: 'ACTIVE' });
      fetchProjects();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to save project');
    }
  };

  const handleDeleteProject = async (id) => {
    if (!window.confirm('Are you sure you want to delete this project?')) return;
    try {
      await managerService.deleteProject(id);
      fetchProjects();
    } catch (err) {
      alert('Delete failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const openEditModal = (proj) => {
    setEditingId(proj.id);
    setFormData({ name: proj.name, description: proj.description || '', status: proj.status });
    setShowModal(true);
  };

  const columns = [
    {
      header: 'Project Name',
      key: 'name',
      render: (r) => (
        <div className="flex flex-col">
          <span className="font-bold text-gray-900">{r.name}</span>
          <span className="text-xs text-gray-400 truncate max-w-xs">{r.description || 'No description'}</span>
        </div>
      ),
    },
    {
      header: 'Status',
      key: 'status',
      render: (r) => (
        <Badge variant={r.status === 'ACTIVE' ? 'success' : 'info'}>
          {r.status}
        </Badge>
      ),
    },
    {
      header: 'Created Date',
      key: 'created_at',
      render: (r) => new Date(r.created_at).toLocaleDateString(),
    },
    {
      header: 'Actions',
      key: 'actions',
      render: (r) => (
        <div className="flex items-center gap-2">
          <button
            onClick={() => openEditModal(r)}
            className="p-1.5 text-gray-400 hover:text-royal-blue rounded transition-fast"
            title="Edit Project"
          >
            <Edit className="w-4 h-4" />
          </button>
          <button
            onClick={() => handleDeleteProject(r.id)}
            className="p-1.5 text-gray-400 hover:text-danger rounded transition-fast"
            title="Delete Project"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="Projects Management">
      <div className="flex flex-col gap-6">
        {success && <Alert type="success" message={success} />}

        {(() => {
          const filteredProjects = projects.filter((p) => {
            if (!searchTerm.trim()) return true;
            const term = searchTerm.toLowerCase().trim();
            const name = (p.name || '').toLowerCase();
            const desc = (p.description || '').toLowerCase();
            const status = (p.status || '').toLowerCase();
            return name.includes(term) || desc.includes(term) || status.includes(term);
          });

          return (
            <DataTable
              columns={columns}
              data={filteredProjects}
              total={searchTerm.trim() ? filteredProjects.length : total}
              page={page}
              pageSize={10}
              onPageChange={setPage}
              searchValue={searchTerm}
              onSearchChange={setSearchTerm}
              searchPlaceholder="Search projects by name, description, status..."
              loading={loading}
              actions={
                <div className="flex items-center gap-2">
                  <Button
                    variant="secondary"
                    onClick={() => setShowTeamModal(true)}
                    className="gap-2 border-primary/30 text-primary hover:bg-blue-50"
                  >
                    <Sparkles className="w-4 h-4 text-royal-blue" />
                    AI Team Matcher
                  </Button>
                  <Button
                    variant="primary"
                    onClick={() => {
                      setEditingId(null);
                      setFormData({ name: '', description: '', status: 'ACTIVE' });
                      setShowModal(true);
                    }}
                    className="gap-2"
                  >
                    <Plus className="w-4 h-4" /> Create Project
                  </Button>
                </div>
              }
            />
          );
        })()}

        {/* Modal for Project Create / Edit */}
        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={editingId ? 'Edit Project' : 'Create New Project'}
        >
          {error && <Alert type="error" message={error} />}
          <form onSubmit={handleSaveProject} className="flex flex-col gap-4">
            <FormField label="Project Name" required>
              <Input
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="AI Analytics Engine"
                required
              />
            </FormField>
            <FormField label="Description">
              <Input
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Brief project summary..."
              />
            </FormField>
            <FormField label="Status" required>
              <Select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                options={[
                  { label: 'Active', value: 'ACTIVE' },
                  { label: 'Completed', value: 'COMPLETED' },
                ]}
              />
            </FormField>
            <div className="flex items-center justify-end gap-3 mt-4">
              <Button variant="secondary" onClick={() => setShowModal(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save Project
              </Button>
            </div>
          </form>
        </Modal>

        {/* AI Team Matcher Modal (Feature #5) */}
        <AITeamSuggestion
          isOpen={showTeamModal}
          onClose={() => setShowTeamModal(false)}
          projects={projects}
          interns={interns}
        />
      </div>
    </DashboardLayout>
  );
};
