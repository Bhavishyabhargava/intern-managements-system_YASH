import api from './api';

export const internService = {
  getDashboard: async () => {
    const response = await api.get('/intern/dashboard');
    return response.data;
  },

  getProfile: async () => {
    const response = await api.get('/intern/profile');
    return response.data;
  },

  updateAvatar: async (avatarUrl) => {
    const response = await api.post('/intern/avatar', { avatar_url: avatarUrl });
    return response.data;
  },

  listTasks: async (params) => {
    const response = await api.get('/intern/tasks', { params });
    return response.data;
  },

  getTaskDetail: async (id) => {
    const response = await api.get(`/intern/tasks/${id}`);
    return response.data;
  },

  updateTaskProgress: async (id, data) => {
    const response = await api.patch(`/intern/tasks/${id}`, data);
    return response.data;
  },

  getNetworkStatus: async () => {
    const response = await api.get('/intern/attendance/network-status');
    return response.data;
  },

  markAttendance: async (action, networkToken = null) => {
    const response = await api.post('/intern/attendance', { action, network_token: networkToken });
    return response.data;
  },

  getAttendanceHistory: async (params) => {
    const response = await api.get('/intern/attendance', { params });
    return response.data;
  },

  applyLeave: async (data) => {
    const response = await api.post('/intern/leaves', data);
    return response.data;
  },

  listLeaves: async (params) => {
    const response = await api.get('/intern/leaves', { params });
    return response.data;
  },
};
