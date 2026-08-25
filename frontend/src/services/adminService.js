import api from './api';

export const adminService = {
  getDashboard: async () => {
    const response = await api.get('/admin/dashboard');
    return response.data;
  },

  getAuditLogs: async (params) => {
    const response = await api.get('/admin/audit-logs', { params });
    return response.data;
  },

  createManager: async (data) => {
    const response = await api.post('/admin/managers', data);
    return response.data;
  },

  listManagers: async (params) => {
    const response = await api.get('/admin/managers', { params });
    return response.data;
  },

  getManagerDetail: async (id) => {
    const response = await api.get(`/admin/managers/${id}`);
    return response.data;
  },

  activateManager: async (id) => {
    const response = await api.patch(`/admin/managers/${id}/activate`);
    return response.data;
  },

  deactivateManager: async (id) => {
    const response = await api.patch(`/admin/managers/${id}/deactivate`);
    return response.data;
  },
};
