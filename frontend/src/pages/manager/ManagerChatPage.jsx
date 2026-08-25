import React, { useState, useEffect, useRef } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { chatService } from '../../services/chatService';
import { useAuth } from '../../context/AuthContext';
import {
  MessageSquare,
  Send,
  Search,
  User,
  Clock,
  CheckCheck,
  Sparkles,
  RefreshCw,
  AlertCircle,
  Briefcase,
  GraduationCap,
  Mail,
  ChevronRight,
  Smile,
  X,
} from 'lucide-react';
import { clsx } from 'clsx';

export const ManagerChatPage = () => {
  const { user } = useAuth();
  const [contacts, setContacts] = useState([]);
  const [selectedContact, setSelectedContact] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [loadingContacts, setLoadingContacts] = useState(true);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);

  const messagesEndRef = useRef(null);
  const pollIntervalRef = useRef(null);

  // Quick suggestions for manager
  const quickReplies = [
    'Great work on your latest task! 🚀',
    'Please make sure to submit your task progress update today.',
    'Let’s schedule a 1-on-1 sync to discuss your project milestone.',
    'I have reviewed your submission and left feedback on the portal.',
    'Can you please share an ETA on this week\'s deliverable?',
  ];

  // Fetch contacts on mount
  useEffect(() => {
    fetchContacts(true);
  }, []);

  // Poll messages every 3 seconds when contact is selected
  useEffect(() => {
    if (selectedContact) {
      fetchMessages(selectedContact.user_id, false);
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = setInterval(() => {
        fetchMessages(selectedContact.user_id, false);
        fetchContacts(false);
      }, 3000);
    }
    return () => {
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
    };
  }, [selectedContact?.user_id]);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const fetchContacts = async (showLoading = false) => {
    try {
      if (showLoading) setLoadingContacts(true);
      const res = await chatService.getContacts();
      const contactList = res.contacts || [];
      setContacts(contactList);

      // Auto-select first contact if none selected
      if (contactList.length > 0 && !selectedContact) {
        setSelectedContact(contactList[0]);
      }
    } catch (err) {
      console.error('Failed to load chat contacts:', err);
      if (showLoading) setError('Unable to load intern contacts.');
    } finally {
      if (showLoading) setLoadingContacts(false);
    }
  };

  const fetchMessages = async (otherUserId, showLoading = false) => {
    try {
      if (showLoading) setLoadingMessages(true);
      const res = await chatService.getChatThread(otherUserId);
      setMessages(res.messages || []);
      if (res.contact) {
        setSelectedContact((prev) => ({ ...prev, ...res.contact }));
      }
    } catch (err) {
      console.error('Failed to load chat thread:', err);
    } finally {
      if (showLoading) setLoadingMessages(false);
    }
  };

  const handleSelectContact = (contact) => {
    setSelectedContact(contact);
    fetchMessages(contact.user_id, true);
  };

  const handleSendMessage = async (e) => {
    e?.preventDefault();
    const text = inputText.trim();
    if (!text || !selectedContact || sending) return;

    // Optimistic UI append
    const tempId = Date.now();
    const optimisticMsg = {
      id: tempId,
      sender_id: user?.id,
      receiver_id: selectedContact.user_id,
      content: text,
      is_read: false,
      created_at: new Date().toISOString(),
      is_self: true,
    };

    setMessages((prev) => [...prev, optimisticMsg]);
    setInputText('');
    setSending(true);

    try {
      const realMsg = await chatService.sendMessage(selectedContact.user_id, text);
      setMessages((prev) =>
        prev.map((m) => (m.id === tempId ? { ...realMsg, is_self: true } : m))
      );
      fetchContacts(false);
    } catch (err) {
      console.error('Failed to send message:', err);
      setMessages((prev) => prev.filter((m) => m.id !== tempId));
      setError('Message failed to send. Please try again.');
    } finally {
      setSending(false);
    }
  };

  const handleQuickReply = (text) => {
    setInputText(text);
  };

  // Filter contacts by search query
  const filteredContacts = contacts.filter((c) =>
    c.full_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    c.subtitle?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    c.email?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatTime = (isoString) => {
    if (!isoString) return '';
    const date = new Date(isoString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const formatDateLabel = (isoString) => {
    if (!isoString) return '';
    const date = new Date(isoString);
    const today = new Date();
    if (date.toDateString() === today.toDateString()) return 'Today';
    return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
  };

  return (
    <DashboardLayout activePageTitle="1-on-1 Intern Chat" fullWidth={true}>
      <div className="h-full w-full flex flex-col bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden min-h-0">
        {/* Top Header Banner */}
        <div className="bg-gradient-to-r from-royal-blue via-blue-600 to-indigo-700 text-white px-5 py-3 flex items-center justify-between shadow-xs shrink-0">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-white/15 backdrop-blur-md flex items-center justify-center border border-white/25 shadow-xs">
              <MessageSquare className="w-4.5 h-4.5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-sm font-bold tracking-tight">Manager 1-on-1 Direct Messaging</h1>
                <span className="px-2 py-0.5 rounded-full bg-white/20 text-white text-[9px] font-bold uppercase tracking-wider">
                  Live
                </span>
              </div>
              <p className="text-[11px] text-blue-100 font-normal">
                Direct synchronized communication with assigned team interns
              </p>
            </div>
          </div>
          <button
            onClick={() => {
              fetchContacts(true);
              if (selectedContact) fetchMessages(selectedContact.user_id, true);
            }}
            className="px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 transition-all text-white text-xs flex items-center gap-1.5 font-medium border border-white/20 cursor-pointer"
            title="Refresh conversation"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Sync</span>
          </button>
        </div>

        {/* Main 2-Column Split Body */}
        <div className="flex-1 flex min-h-0 overflow-hidden w-full">
          {/* Left Column: Fixed Width Intern Contacts List with dedicated Scrollbar */}
          <div className="w-72 md:w-80 shrink-0 border-r border-gray-200 flex flex-col bg-gray-50/70 min-h-0 h-full">
            {/* Contacts Header & Search Bar */}
            <div className="p-3 border-b border-gray-200 bg-white shrink-0">
              <div className="flex items-center justify-between mb-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-gray-500">
                  Team Interns ({contacts.length})
                </span>
                <span className="text-[10px] text-gray-400 font-semibold">
                  {contacts.filter((c) => c.unread_count > 0).length} unread
                </span>
              </div>
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-gray-400 absolute left-2.5 top-2.5" />
                <input
                  type="text"
                  placeholder="Search interns..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-8 pr-7 py-1.5 text-xs bg-gray-50 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue transition-all"
                />
                {searchQuery && (
                  <button
                    onClick={() => setSearchQuery('')}
                    className="absolute right-2 top-2 text-gray-400 hover:text-gray-600"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            </div>

            {/* Contacts Scrollable List */}
            <div className="flex-1 overflow-y-auto divide-y divide-gray-100 min-h-0 custom-scrollbar">
              {loadingContacts ? (
                <div className="p-6 text-center text-xs text-gray-400 font-medium">
                  Loading interns...
                </div>
              ) : filteredContacts.length === 0 ? (
                <div className="p-6 text-center text-xs text-gray-400 font-medium flex flex-col items-center gap-2">
                  <User className="w-7 h-7 text-gray-300" />
                  <span>No matching interns</span>
                </div>
              ) : (
                filteredContacts.map((contact) => {
                  const isSelected = selectedContact?.user_id === contact.user_id;
                  return (
                    <div
                      key={contact.user_id}
                      onClick={() => handleSelectContact(contact)}
                      className={clsx(
                        'p-3 flex items-start gap-2.5 cursor-pointer transition-all border-l-3',
                        isSelected
                          ? 'bg-blue-50/90 border-royal-blue shadow-2xs'
                          : 'hover:bg-gray-100/80 bg-white border-transparent'
                      )}
                    >
                      {/* Avatar with Online Dot */}
                      <div className="relative shrink-0 mt-0.5">
                        <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-royal-blue to-indigo-600 text-white flex items-center justify-center font-bold text-xs shadow-xs">
                          {contact.full_name?.charAt(0)?.toUpperCase() || 'I'}
                        </div>
                        <span
                          className={clsx(
                            'absolute bottom-0 right-0 w-2.5 h-2.5 rounded-full border border-white',
                            contact.is_online ? 'bg-emerald-500' : 'bg-gray-300'
                          )}
                        />
                      </div>

                      {/* Contact Info & Preview */}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-1 mb-0.5">
                          <h4 className="text-xs font-bold text-gray-900 truncate">
                            {contact.full_name}
                          </h4>
                          {contact.last_message_at && (
                            <span className="text-[9px] text-gray-400 shrink-0">
                              {formatDateLabel(contact.last_message_at)}
                            </span>
                          )}
                        </div>
                        <p className="text-[10px] text-gray-500 truncate mb-1">
                          {contact.subtitle || contact.email}
                        </p>
                        <div className="flex items-center justify-between">
                          <p className="text-[10px] text-gray-600 truncate max-w-[150px]">
                            {contact.last_message || (
                              <span className="italic text-gray-400">No messages yet</span>
                            )}
                          </p>
                          {contact.unread_count > 0 && (
                            <span className="px-1.5 py-0.2 rounded-full bg-royal-blue text-white text-[9px] font-bold shadow-xs shrink-0">
                              {contact.unread_count}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>

          {/* Right Column: Full-Width Chat Window */}
          {selectedContact ? (
            <div className="flex-1 flex flex-col min-h-0 bg-slate-50/40 overflow-hidden h-full">
              {/* Chat Window Header */}
              <div className="px-5 py-3 bg-white border-b border-gray-200 flex items-center justify-between shrink-0 shadow-2xs">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-royal-blue to-indigo-600 text-white flex items-center justify-center font-bold text-xs shadow-sm">
                    {selectedContact.full_name?.charAt(0)?.toUpperCase() || 'I'}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="text-xs font-bold text-gray-900">
                        {selectedContact.full_name}
                      </h3>
                      <span className="px-1.5 py-0.2 bg-blue-100 text-royal-blue rounded text-[9px] font-bold uppercase tracking-wider">
                        {selectedContact.role}
                      </span>
                    </div>
                    <div className="flex items-center gap-3 text-[11px] text-gray-500 mt-0.5">
                      {selectedContact.subtitle && (
                        <span className="flex items-center gap-1">
                          <GraduationCap className="w-3 h-3 text-royal-blue" />
                          <span className="truncate max-w-[250px]">{selectedContact.subtitle}</span>
                        </span>
                      )}
                      <span className="flex items-center gap-1">
                        <Mail className="w-3 h-3 text-gray-400" />
                        <span>{selectedContact.email}</span>
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Error Alert */}
              {error && (
                <div className="m-2.5 p-2 bg-red-50 border border-red-200 text-red-700 rounded-lg text-xs flex items-center gap-2 shrink-0">
                  <AlertCircle className="w-3.5 h-3.5 shrink-0" />
                  <span>{error}</span>
                  <button
                    onClick={() => setError(null)}
                    className="ml-auto text-xs font-bold underline"
                  >
                    Dismiss
                  </button>
                </div>
              )}

              {/* Message Thread History with dedicated Scrollbar */}
              <div className="flex-1 overflow-y-auto p-5 space-y-3.5 min-h-0 custom-scrollbar">
                {loadingMessages ? (
                  <div className="h-full flex items-center justify-center text-xs text-gray-400 font-medium">
                    Loading conversation...
                  </div>
                ) : messages.length === 0 ? (
                  <div className="h-full flex flex-col items-center justify-center text-center p-6 text-gray-400">
                    <div className="w-12 h-12 rounded-2xl bg-blue-50 flex items-center justify-center text-royal-blue mb-2.5 shadow-xs">
                      <MessageSquare className="w-6 h-6" />
                    </div>
                    <h4 className="text-xs font-bold text-gray-800 mb-1">
                      Direct 1-on-1 Chat with {selectedContact.full_name}
                    </h4>
                    <p className="text-[11px] max-w-sm text-gray-500">
                      Send guidance, discuss tasks, share feedback, or answer questions directly.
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
                            'max-w-[70%] px-3.5 py-2 rounded-2xl text-xs leading-relaxed shadow-sm break-words',
                            isSelf
                              ? 'bg-gradient-to-r from-royal-blue to-blue-600 text-white rounded-br-none shadow-blue-100'
                              : 'bg-white text-gray-800 border border-gray-200/90 rounded-bl-none shadow-2xs'
                          )}
                        >
                          <p className="whitespace-pre-wrap">{msg.content}</p>
                        </div>
                        <div className="flex items-center gap-1.5 mt-0.5 px-1">
                          <span className="text-[9px] text-gray-400">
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

              {/* Quick Reply Suggestions */}
              <div className="px-5 py-1.5 bg-gray-50/90 border-t border-gray-200/80 flex items-center gap-1.5 overflow-x-auto no-scrollbar shrink-0">
                <span className="text-[10px] font-bold text-gray-500 flex items-center gap-1 shrink-0">
                  <Sparkles className="w-3 h-3 text-royal-blue" /> Quick:
                </span>
                {quickReplies.map((reply, i) => (
                  <button
                    key={i}
                    onClick={() => handleQuickReply(reply)}
                    className="px-2.5 py-0.5 bg-white hover:bg-blue-50 border border-gray-200 hover:border-royal-blue/40 text-gray-600 hover:text-royal-blue rounded-full text-[10px] whitespace-nowrap transition-all shadow-2xs cursor-pointer font-medium"
                  >
                    {reply}
                  </button>
                ))}
              </div>

              {/* Message Input Box */}
              <form
                onSubmit={handleSendMessage}
                className="p-3 bg-white border-t border-gray-200 flex items-center gap-2.5 shrink-0"
              >
                <input
                  type="text"
                  placeholder={`Type a direct message to ${selectedContact.full_name}...`}
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  className="flex-1 px-3.5 py-2 text-xs bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-royal-blue/30 focus:border-royal-blue transition-all"
                />
                <button
                  type="submit"
                  disabled={!inputText.trim() || sending}
                  className={clsx(
                    'px-4 py-2 rounded-xl font-bold text-xs flex items-center gap-1.5 transition-all shadow-xs',
                    inputText.trim() && !sending
                      ? 'bg-royal-blue hover:bg-blue-700 text-white cursor-pointer shadow-royal-blue/20'
                      : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                  )}
                >
                  <span>Send</span>
                  <Send className="w-3.5 h-3.5" />
                </button>
              </form>
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center p-8 text-center text-gray-400">
              Select an intern from the left panel to open chat.
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default ManagerChatPage;
