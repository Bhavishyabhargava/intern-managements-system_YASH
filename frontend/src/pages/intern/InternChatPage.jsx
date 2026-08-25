import React, { useState, useEffect, useRef } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { chatService } from '../../services/chatService';
import { useAuth } from '../../context/AuthContext';
import {
  MessageSquare,
  Send,
  User,
  Clock,
  CheckCheck,
  Sparkles,
  RefreshCw,
  AlertCircle,
  Briefcase,
  Mail,
  Shield,
  HelpCircle,
} from 'lucide-react';
import { clsx } from 'clsx';

export const InternChatPage = () => {
  const { user } = useAuth();
  const [managerContact, setManagerContact] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);

  const messagesEndRef = useRef(null);
  const pollIntervalRef = useRef(null);

  // Quick suggestions for intern
  const quickQuestions = [
    'Hi Sir, I have updated my task progress on the portal. ✅',
    'Could you please review my latest project submission?',
    'I had a quick question regarding the project requirements.',
    'Thank you for the guidance, applying the changes now! 🚀',
  ];

  // Fetch initial manager contact and thread
  useEffect(() => {
    initChat();
    return () => {
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
    };
  }, []);

  // Polling setup
  useEffect(() => {
    if (managerContact) {
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = setInterval(() => {
        fetchThread(managerContact.user_id, false);
      }, 3000);
    }
  }, [managerContact?.user_id]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const initChat = async () => {
    try {
      setLoading(true);
      const res = await chatService.getContacts();
      const contacts = res.contacts || [];
      if (contacts.length > 0) {
        const mgr = contacts[0];
        setManagerContact(mgr);
        await fetchThread(mgr.user_id, true);
      } else {
        setLoading(false);
      }
    } catch (err) {
      console.error('Failed to initialize intern chat:', err);
      setError('Unable to load manager contact.');
      setLoading(false);
    }
  };

  const fetchThread = async (mgrUserId, isInitial = false) => {
    try {
      const res = await chatService.getChatThread(mgrUserId);
      setMessages(res.messages || []);
      if (res.contact) {
        setManagerContact((prev) => ({ ...prev, ...res.contact }));
      }
    } catch (err) {
      console.error('Failed to fetch chat thread:', err);
    } finally {
      if (isInitial) setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e?.preventDefault();
    const text = inputText.trim();
    if (!text || !managerContact || sending) return;

    // Optimistic append
    const tempId = Date.now();
    const optimisticMsg = {
      id: tempId,
      sender_id: user?.id,
      receiver_id: managerContact.user_id,
      content: text,
      is_read: false,
      created_at: new Date().toISOString(),
      is_self: true,
    };

    setMessages((prev) => [...prev, optimisticMsg]);
    setInputText('');
    setSending(true);

    try {
      const realMsg = await chatService.sendMessage(managerContact.user_id, text);
      setMessages((prev) =>
        prev.map((m) => (m.id === tempId ? { ...realMsg, is_self: true } : m))
      );
    } catch (err) {
      console.error('Failed to send message:', err);
      setMessages((prev) => prev.filter((m) => m.id !== tempId));
      setError('Message failed to send. Please try again.');
    } finally {
      setSending(false);
    }
  };

  const handleQuickQuestion = (question) => {
    setInputText(question);
  };

  const formatTime = (isoString) => {
    if (!isoString) return '';
    const date = new Date(isoString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <DashboardLayout activePageTitle="Manager 1-on-1 Chat" fullWidth={true}>
      <div className="flex-1 flex flex-col bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden min-h-0 w-full">
        {/* Top Header Banner */}
        <div className="bg-gradient-to-r from-royal-blue via-blue-600 to-indigo-700 text-white px-6 py-3.5 flex items-center justify-between shadow-sm shrink-0">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-white/15 backdrop-blur-md flex items-center justify-center border border-white/25 shadow-xs">
              <MessageSquare className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-bold tracking-tight">Manager Direct 1-on-1 Chat</h1>
                <span className="px-2 py-0.5 rounded-full bg-white/20 text-white text-[10px] font-semibold">
                  Live Sync
                </span>
              </div>
              <p className="text-xs text-blue-100 font-normal">
                Ask questions, share updates, and receive direct guidance from your supervisor
              </p>
            </div>
          </div>
          <button
            onClick={() => {
              if (managerContact) fetchThread(managerContact.user_id, true);
            }}
            className="px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 transition-all text-white text-xs flex items-center gap-1.5 font-medium border border-white/20 cursor-pointer"
            title="Refresh chat"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Sync</span>
          </button>
        </div>

        {/* Manager Info Card Bar */}
        {managerContact && (
          <div className="px-6 py-3 bg-blue-50/70 border-b border-blue-100/80 flex items-center justify-between shrink-0 shadow-2xs">
            <div className="flex items-center gap-3">
              <div className="relative">
                <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-royal-blue to-indigo-600 text-white flex items-center justify-center font-bold text-sm shadow-sm">
                  {managerContact.full_name?.charAt(0)?.toUpperCase() || 'M'}
                </div>
                <span
                  className={clsx(
                    'absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-white',
                    managerContact.is_online ? 'bg-emerald-500' : 'bg-gray-300'
                  )}
                  title={managerContact.is_online ? 'Online' : 'Offline'}
                />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-gray-900">
                    {managerContact.full_name}
                  </span>
                  <span className="px-2 py-0.5 bg-blue-100 text-royal-blue rounded text-[10px] font-bold uppercase tracking-wider">
                    Supervisor
                  </span>
                </div>
                <div className="flex items-center gap-3 text-xs text-gray-500 mt-0.5">
                  {managerContact.subtitle && (
                    <span className="flex items-center gap-1">
                      <Briefcase className="w-3.5 h-3.5 text-royal-blue" />
                      <span>{managerContact.subtitle}</span>
                    </span>
                  )}
                  <span className="flex items-center gap-1">
                    <Mail className="w-3.5 h-3.5 text-gray-400" />
                    <span>{managerContact.email}</span>
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Error Alert */}
        {error && (
          <div className="m-3 p-2.5 bg-red-50 border border-red-200 text-red-700 rounded-lg text-xs flex items-center gap-2 shrink-0">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="ml-auto text-xs font-bold underline"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Message Thread History */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-50/40 min-h-0">
          {loading ? (
            <div className="h-full flex items-center justify-center text-xs text-gray-400 font-medium">
              Loading chat conversation...
            </div>
          ) : !managerContact ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-6 text-gray-400">
              <User className="w-12 h-12 text-gray-300 mb-2" />
              <h4 className="text-sm font-bold text-gray-700 mb-1">No Assigned Manager Found</h4>
              <p className="text-xs max-w-sm text-gray-400">
                You will be able to chat once a Department Manager is assigned to your profile.
              </p>
            </div>
          ) : messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-6 text-gray-400">
              <div className="w-14 h-14 rounded-2xl bg-blue-50 flex items-center justify-center text-royal-blue mb-3 shadow-xs">
                <MessageSquare className="w-7 h-7" />
              </div>
              <h4 className="text-sm font-bold text-gray-800 mb-1">
                Say Hello to {managerContact.full_name}!
              </h4>
              <p className="text-xs max-w-md text-gray-500">
                Reach out for task help, milestone reviews, or feedback anytime.
              </p>
            </div>
          ) : (
            messages.map((msg, index) => {
              const isSelf = msg.is_self;
              return (
                <div
                  key={msg.id || index}
                  className={clsx(
                    'flex flex-col',
                    isSelf ? 'items-end' : 'items-start'
                  )}
                >
                  <div
                    className={clsx(
                      'max-w-[70%] px-4 py-2.5 rounded-2xl text-xs leading-relaxed shadow-sm break-words',
                      isSelf
                        ? 'bg-gradient-to-r from-royal-blue to-blue-600 text-white rounded-br-none shadow-blue-100'
                        : 'bg-white text-gray-800 border border-gray-200/90 rounded-bl-none shadow-2xs'
                    )}
                  >
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                  <div className="flex items-center gap-1.5 mt-1 px-1">
                    <span className="text-[10px] text-gray-400">
                      {formatTime(msg.created_at)}
                    </span>
                    {isSelf && (
                      <CheckCheck
                        className={clsx(
                          'w-3 h-3',
                          msg.is_read ? 'text-blue-500 font-bold' : 'text-gray-300'
                        )}
                        title={msg.is_read ? 'Read' : 'Delivered'}
                      />
                    )}
                  </div>
                </div>
              );
            })
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Question Suggestions */}
        {managerContact && (
          <div className="px-6 py-2 bg-gray-50/90 border-t border-gray-200/80 flex items-center gap-2 overflow-x-auto no-scrollbar shrink-0">
            <span className="text-[11px] font-bold text-gray-500 flex items-center gap-1 shrink-0">
              <Sparkles className="w-3.5 h-3.5 text-royal-blue" /> Suggestions:
            </span>
            {quickQuestions.map((q, i) => (
              <button
                key={i}
                onClick={() => handleQuickQuestion(q)}
                className="px-3 py-1 bg-white hover:bg-blue-50 border border-gray-200 hover:border-royal-blue/40 text-gray-600 hover:text-royal-blue rounded-full text-[11px] whitespace-nowrap transition-all shadow-2xs cursor-pointer font-medium"
              >
                {q}
              </button>
            ))}
          </div>
        )}

        {/* Message Input Bar */}
        {managerContact && (
          <form
            onSubmit={handleSendMessage}
            className="p-4 bg-white border-t border-gray-200 flex items-center gap-3 shrink-0"
          >
            <input
              type="text"
              placeholder={`Send a direct message to ${managerContact.full_name}...`}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              className="flex-1 px-4 py-2.5 text-xs bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue transition-all"
            />
            <button
              type="submit"
              disabled={!inputText.trim() || sending}
              className={clsx(
                'px-5 py-2.5 rounded-xl font-bold text-xs flex items-center gap-2 transition-all shadow-sm',
                inputText.trim() && !sending
                  ? 'bg-royal-blue hover:bg-blue-700 text-white cursor-pointer shadow-royal-blue/20'
                  : 'bg-gray-100 text-gray-400 cursor-not-allowed'
              )}
            >
              <span>Send</span>
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        )}
      </div>
    </DashboardLayout>
  );
};

export default InternChatPage;
