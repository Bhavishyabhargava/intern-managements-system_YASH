import api from './api';

export const aiService = {
  // Feature #1: Task Difficulty & Time Estimation
  predictTaskDifficulty: async (data) => {
    const response = await api.post('/ai/tasks/predict-difficulty', data);
    return response.data;
  },

  // Feature #8: Resume Analyzer
  analyzeResume: async (formData) => {
    const response = await api.post('/ai/resume/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  matchResumeSkills: async (data) => {
    const response = await api.post('/ai/resume/match-skills', data);
    return response.data;
  },

  // Feature #2: Performance Insights & Evaluation
  getPerformanceInsights: async (data) => {
    const response = await api.post('/ai/performance/insights', data);
    return response.data;
  },

  // Feature #3: Skill Gap & Learning Roadmap
  analyzeSkillGap: async (data) => {
    const response = await api.post('/ai/skills/analyze-gap', data);
    return response.data;
  },

  analyzeSkillGapFromResume: async (formData) => {
    const response = await api.post('/ai/skills/analyze-from-resume', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Feature #4: Smart Email Composer
  composeEmail: async (data) => {
    const response = await api.post('/ai/email/compose', data);
    return response.data;
  },

  // Feature #5: Team Collaboration Matcher
  matchTeam: async (data) => {
    const response = await api.post('/ai/teams/match', data);
    return response.data;
  },

  // Feature #7: Workload Predictor & Capacity Forecast
  forecastWorkload: async (data) => {
    const response = await api.post('/ai/workload/forecast', data);
    return response.data;
  },

  // Feature #6: AI Mock Interview Prep Assistant
  startInterview: async (data) => {
    const response = await api.post('/ai/interview/start', data);
    return response.data;
  },

  submitInterviewAnswer: async (data) => {
    const response = await api.post('/ai/interview/answer', data);
    return response.data;
  },
};
