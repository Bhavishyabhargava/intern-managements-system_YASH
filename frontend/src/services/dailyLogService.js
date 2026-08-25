import api from './api';

export const dailyLogService = {
  /**
   * Submit or update a daily task log (Intern).
   */
  submitDailyLog: async (data) => {
    const response = await api.post('/daily-logs', data);
    return response.data;
  },

  /**
   * Fetch paginated list of submitted daily logs for current Intern.
   */
  getMyLogs: async (params = {}) => {
    const response = await api.get('/daily-logs/my', { params });
    return response.data;
  },

  /**
   * Fetch personal daily log statistics for current Intern.
   */
  getMyStats: async () => {
    const response = await api.get('/daily-logs/my/stats');
    return response.data;
  },

  /**
   * Fetch daily task log for a specific date (Intern).
   */
  getMyLogByDate: async (logDate) => {
    const response = await api.get(`/daily-logs/my/${logDate}`);
    return response.data;
  },

  /**
   * List supervised interns' daily task logs with filters (Manager).
   */
  getManagerLogs: async (params = {}) => {
    const response = await api.get('/daily-logs/manager/list', { params });
    return response.data;
  },

  /**
   * Fetch daily task logs review statistics (Manager).
   */
  getManagerStats: async () => {
    const response = await api.get('/daily-logs/manager/stats');
    return response.data;
  },

  /**
   * Accept or decline an intern's daily task log with feedback (Manager).
   */
  reviewLog: async (logId, data) => {
    const response = await api.patch(`/daily-logs/manager/${logId}/review`, data);
    return response.data;
  },
};

export default dailyLogService;
