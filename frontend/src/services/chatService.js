import api from './api';

export const chatService = {
  /**
   * Fetch eligible 1-on-1 chat contacts (interns for manager, manager for intern).
   */
  getContacts: async () => {
    const response = await api.get('/chat/contacts');
    return response.data;
  },

  /**
   * Fetch chat messages thread with a specific contact.
   */
  getChatThread: async (otherUserId, params = {}) => {
    const response = await api.get(`/chat/messages/${otherUserId}`, { params });
    return response.data;
  },

  /**
   * Send a direct 1-on-1 message.
   */
  sendMessage: async (receiverId, content) => {
    const response = await api.post('/chat/send', {
      receiver_id: receiverId,
      content,
    });
    return response.data;
  },

  /**
   * Mark all unread messages from a contact as read.
   */
  markAsRead: async (otherUserId) => {
    const response = await api.patch(`/chat/read/${otherUserId}`);
    return response.data;
  },

  /**
   * Get total unread chat messages count for current user.
   */
  getUnreadCount: async () => {
    const response = await api.get('/chat/unread-count');
    return response.data;
  },
};

export default chatService;
