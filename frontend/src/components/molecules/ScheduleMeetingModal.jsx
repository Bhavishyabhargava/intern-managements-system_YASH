import React, { useState } from 'react';
import { Video, Calendar, Clock, Link as LinkIcon, Sparkles, CheckCircle, AlertCircle, RefreshCw } from 'lucide-react';
import { Modal } from './Modal';
import { FormField } from './FormField';
import { Input } from '../atoms/Input';
import { Select } from '../atoms/Select';
import { Button } from '../atoms/Button';
import { Alert } from './Alert';
import { managerService } from '../../services/managerService';

export const ScheduleMeetingModal = ({ isOpen, onClose, interns = [], onSuccess }) => {
  const generateMeetUrl = () => {
    const chars = 'abcdefghijklmnopqrstuvwxyz';
    const randPart = (len) => Array.from({ length: len }, () => chars[Math.floor(Math.random() * chars.length)]).join('');
    return `https://meet.google.com/${randPart(3)}-${randPart(4)}-${randPart(3)}`;
  };

  const [formData, setFormData] = useState({
    intern_id: '',
    title: 'Weekly 1-on-1 Performance Sync & Sprint Review',
    scheduled_time: new Date(Date.now() + 3600000).toISOString().slice(0, 16), // 1 hour from now
    meeting_link: generateMeetUrl(),
    agenda: 'Review sprint deliverables, discuss blockers, and align on upcoming milestones.',
  });

  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const handleRegenerateLink = () => {
    setFormData((prev) => ({ ...prev, meeting_link: generateMeetUrl() }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.intern_id) {
      setError('Please select an intern to meet with.');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const payload = {
        intern_id: parseInt(formData.intern_id),
        title: formData.title,
        scheduled_time: new Date(formData.scheduled_time).toLocaleString('en-US', {
          dateStyle: 'medium',
          timeStyle: 'short',
        }),
        meeting_link: formData.meeting_link,
        agenda: formData.agenda,
      };

      const res = await managerService.scheduleMeeting(payload);
      if (res.data) {
        setSuccess('1-on-1 Sync Meeting scheduled! Intern has been notified via dashboard & email.');
        setTimeout(() => {
          if (onSuccess) onSuccess(res.data);
          onClose();
          setSuccess('');
        }, 1500);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to schedule meeting. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Schedule 1-on-1 Google Meet Sync"
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        {error && <Alert type="error" message={error} />}
        {success && <Alert type="success" message={success} />}

        <FormField label="Select Supervised Intern" required>
          <Select
            value={formData.intern_id}
            onChange={(e) => setFormData({ ...formData, intern_id: e.target.value })}
            required
          >
            <option value="">Choose an intern...</option>
            {interns.map((i) => (
              <option key={i.id} value={i.id}>
                {i.user?.full_name || `Intern #${i.id}`} ({i.user?.email || i.major || 'Intern'})
              </option>
            ))}
          </Select>
        </FormField>

        <FormField label="Meeting Topic / Title" required>
          <Input
            value={formData.title}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            placeholder="Weekly 1-on-1 Sprint Review"
            required
          />
        </FormField>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <FormField label="Date & Time" required>
            <Input
              type="datetime-local"
              value={formData.scheduled_time}
              onChange={(e) => setFormData({ ...formData, scheduled_time: e.target.value })}
              required
            />
          </FormField>

          <FormField label="Google Meet Link" required>
            <div className="flex items-center gap-1.5">
              <Input
                value={formData.meeting_link}
                onChange={(e) => setFormData({ ...formData, meeting_link: e.target.value })}
                placeholder="https://meet.google.com/abc-defg-hij"
                required
              />
              <button
                type="button"
                onClick={handleRegenerateLink}
                className="p-2.5 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg shrink-0 transition-colors"
                title="Generate new Meet room link"
              >
                <RefreshCw className="w-4 h-4" />
              </button>
            </div>
          </FormField>
        </div>

        <FormField label="Discussion Agenda / Notes">
          <textarea
            value={formData.agenda}
            onChange={(e) => setFormData({ ...formData, agenda: e.target.value })}
            rows={3}
            placeholder="Key discussion points, review goals, blockers..."
            className="w-full px-3.5 py-2 text-xs border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary resize-none"
          />
        </FormField>

        <div className="flex items-center justify-end gap-2 pt-2 border-t border-gray-100">
          <Button variant="secondary" onClick={onClose} type="button">
            Cancel
          </Button>
          <Button
            type="submit"
            variant="primary"
            disabled={loading || !formData.intern_id}
            className="gap-2 shadow-md shadow-primary/20"
          >
            <Video className="w-4 h-4" />
            {loading ? 'Scheduling & Dispatching...' : 'Schedule & Notify Intern'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};
