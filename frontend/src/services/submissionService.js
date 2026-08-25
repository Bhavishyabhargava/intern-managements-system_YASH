import api from './api';

export const submissionService = {
  uploadSubmission: async (formData) => {
    const response = await api.post('/submissions/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getMySubmissions: async (params) => {
    const response = await api.get('/submissions/my', { params });
    return response.data;
  },

  getManagerSubmissions: async (params) => {
    const response = await api.get('/submissions/manager', { params });
    return response.data;
  },

  reviewSubmission: async (submissionId, data) => {
    const response = await api.patch(`/submissions/${submissionId}/review`, data);
    return response.data;
  },

  downloadSubmissionUrl: (submissionId) => {
    const baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
    const token = localStorage.getItem('token');
    return `${baseURL}/submissions/${submissionId}/download?token=${token || ''}`;
  },

  downloadSubmissionBlob: async (submissionId, fileName) => {
    const response = await api.get(`/submissions/${submissionId}/download`, {
      responseType: 'blob',
    });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', fileName || 'project_submission.zip');
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};
