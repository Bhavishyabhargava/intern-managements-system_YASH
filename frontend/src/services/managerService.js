import api from './api';

export const managerService = {
  getDashboard: async () => {
    const response = await api.get('/manager/dashboard');
    return response.data;
  },

  getProfile: async () => {
    const response = await api.get('/manager/profile');
    return response.data;
  },

  registerIntern: async (data) => {
    const response = await api.post('/manager/interns', data);
    return response.data;
  },

  bulkUploadInterns: async (formData) => {
    const response = await api.post('/manager/interns/bulk-upload', formData);
    return response.data;
  },

  listInterns: async (params) => {
    const response = await api.get('/manager/interns', { params });
    return response.data;
  },

  getInternDetail: async (id) => {
    const response = await api.get(`/manager/interns/${id}`);
    return response.data;
  },

  updateIntern: async (id, data) => {
    const response = await api.put(`/manager/interns/${id}`, data);
    return response.data;
  },

  deleteIntern: async (id) => {
    const response = await api.delete(`/manager/interns/${id}`);
    return response.data;
  },

  getInternAttendance: async (internId, params) => {
    const response = await api.get(`/manager/interns/${internId}/attendance`, { params });
    return response.data;
  },

  // 📹 1-on-1 Google Meet Sync Scheduler
  scheduleMeeting: async (data) => {
    const response = await api.post('/manager/meetings/schedule', data);
    return response.data;
  },

  // Projects
  createProject: async (data) => {
    const response = await api.post('/manager/projects', data);
    return response.data;
  },

  listProjects: async (params) => {
    const response = await api.get('/manager/projects', { params });
    return response.data;
  },

  getProjectDetail: async (id) => {
    const response = await api.get(`/manager/projects/${id}`);
    return response.data;
  },

  updateProject: async (id, data) => {
    const response = await api.put(`/manager/projects/${id}`, data);
    return response.data;
  },

  deleteProject: async (id) => {
    const response = await api.delete(`/manager/projects/${id}`);
    return response.data;
  },

  // Tasks
  createTask: async (data) => {
    const response = await api.post('/manager/tasks', data);
    return response.data;
  },

  listTasks: async (params) => {
    const response = await api.get('/manager/tasks', { params });
    return response.data;
  },

  updateTask: async (id, data) => {
    const response = await api.put(`/manager/tasks/${id}`, data);
    return response.data;
  },

  // Leaves
  listLeaves: async (params) => {
    const response = await api.get('/manager/leaves', { params });
    return response.data;
  },

  processLeave: async (id, status) => {
    const response = await api.patch(`/manager/leaves/${id}`, { status });
    return response.data;
  },
};
