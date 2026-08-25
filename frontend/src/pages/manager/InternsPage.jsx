import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { DataTable } from '../../components/organisms/DataTable';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { Modal } from '../../components/molecules/Modal';
import { FormField } from '../../components/molecules/FormField';
import { Input } from '../../components/atoms/Input';
import { Alert } from '../../components/molecules/Alert';
import { ResumeUploader } from '../../components/molecules/ResumeUploader';
import { ScheduleMeetingModal } from '../../components/molecules/ScheduleMeetingModal';
import { BulkInternImportModal } from '../../components/molecules/BulkInternImportModal';
import { managerService } from '../../services/managerService';
import {
  Plus,
  Trash2,
  Sparkles,
  Video,
  Phone,
  Calendar,
  Building2,
  GraduationCap,
  Upload,
  User,
  CheckCircle2,
  Clock,
  Image as ImageIcon,
  FileSpreadsheet,
} from 'lucide-react';

export const InternsPage = () => {
  const [interns, setInterns] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showBulkModal, setShowBulkModal] = useState(false);
  const [showMeetingModal, setShowMeetingModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState('manual'); // 'manual' or 'resume'
  const [resumeData, setResumeData] = useState(null);

  const initialFormState = {
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    phone: '',
    college: '',
    major: '',
    start_date: '',
    end_date: '',
    avatar_url: '',
  };

  const [formData, setFormData] = useState(initialFormState);
  const [avatarPreview, setAvatarPreview] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchInterns = async () => {
    try {
      setLoading(true);
      const res = await managerService.listInterns({
        page,
        page_size: 10,
        search: searchTerm.trim() || undefined,
      });
      const items = res.data?.items || res.items || [];
      const totalCount = res.data?.total ?? res.total ?? 0;
      setInterns(items);
      setTotal(totalCount);
    } catch (err) {
      console.error('Failed to fetch interns', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const handler = setTimeout(() => {
      fetchInterns();
    }, 250);
    return () => clearTimeout(handler);
  }, [page, searchTerm]);

  const handleSearchChange = (val) => {
    setSearchTerm(val);
    setPage(1);
  };

  const handleAvatarFile = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 2 * 1024 * 1024) {
        setError('Avatar image size must be under 2MB.');
        return;
      }
      const reader = new FileReader();
      reader.onloadend = () => {
        setAvatarPreview(reader.result);
        setFormData((prev) => ({ ...prev, avatar_url: reader.result }));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleRegisterIntern = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    const fullName = `${formData.first_name.trim()} ${formData.last_name.trim()}`.trim();
    if (!fullName) {
      setError('Please provide at least a First Name or Full Name.');
      return;
    }

    const payload = {
      ...formData,
      full_name: fullName,
      first_name: formData.first_name.trim(),
      last_name: formData.last_name.trim(),
      email: formData.email.trim(),
      phone: formData.phone.trim() || null,
      college: formData.college.trim() || 'General',
      major: formData.major.trim() || 'General',
      start_date: formData.start_date || null,
      end_date: formData.end_date || null,
      avatar_url: formData.avatar_url || null,
    };

    try {
      await managerService.registerIntern(payload);
      setSuccess(`🎉 Intern "${fullName}" registered successfully! Welcome email dispatched.`);
      setShowModal(false);
      setResumeData(null);
      setFormData(initialFormState);
      setAvatarPreview('');
      fetchInterns();
    } catch (err) {
      setError(
        err.response?.data?.message ||
        err.response?.data?.data?.details ||
        err.message ||
        'Failed to register intern'
      );
    }
  };

  const handleResumeAnalysisComplete = (parsedData) => {
    setResumeData(parsedData);
    const rawName = parsedData.personal_info?.full_name || '';
    const nameParts = rawName.split(' ');
    const fName = nameParts[0] || '';
    const lName = nameParts.slice(1).join(' ') || '';

    setFormData((prev) => ({
      ...prev,
      first_name: fName || prev.first_name,
      last_name: lName || prev.last_name,
      email: parsedData.personal_info?.email || prev.email,
      phone: parsedData.personal_info?.phone || prev.phone,
      college: parsedData.education?.college || prev.college,
      major: parsedData.education?.major || prev.major,
      password: prev.password || 'Welcome@123',
    }));
    setActiveTab('manual');
  };

  const handleDeleteIntern = async (id, name) => {
    if (!window.confirm(`Are you sure you want to remove ${name || 'this intern'}?`)) return;
    try {
      await managerService.deleteIntern(id);
      fetchInterns();
    } catch (err) {
      alert('Delete failed: ' + (err.response?.data?.message || err.message));
    }
  };

  const isInternActive = (intern) => {
    if (!intern.end_date) return true;
    const today = new Date().toISOString().split('T')[0];
    return intern.end_date >= today;
  };

  const columns = [
    {
      header: 'Intern Details',
      key: 'user.full_name',
      render: (r) => {
        const name = r.user?.full_name || `Intern #${r.id}`;
        const initials = name
          .split(' ')
          .map((n) => n[0])
          .slice(0, 2)
          .join('')
          .toUpperCase();
        const active = isInternActive(r);

        return (
          <div className="flex items-center gap-3">
            <div className="relative shrink-0">
              {r.avatar_url ? (
                <img
                  src={r.avatar_url}
                  alt={name}
                  className="w-10 h-10 rounded-full object-cover border border-gray-200 shadow-sm"
                />
              ) : (
                <div
                  className={`w-10 h-10 rounded-full flex items-center justify-center font-bold text-xs shadow-sm ${active
                    ? 'bg-gradient-to-tr from-blue-600 to-indigo-500 text-white'
                    : 'bg-gray-200 text-gray-600'
                    }`}
                >
                  {initials || <User className="w-5 h-5" />}
                </div>
              )}
              <span
                className={`absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-white ${active ? 'bg-emerald-500' : 'bg-gray-400'
                  }`}
                title={active ? 'Active Intern' : 'Tenure Completed'}
              />
            </div>
            <div className="flex flex-col min-w-0">
              <span className="font-bold text-gray-900 truncate flex items-center gap-1.5">
                {name}
              </span>
              <span className="text-xs text-gray-500 truncate">{r.user?.email || 'N/A'}</span>
            </div>
          </div>
        );
      },
    },
    {
      header: 'Contact',
      key: 'phone',
      render: (r) => (
        <div className="flex items-center gap-1.5 text-xs text-gray-700 font-medium">
          {r.phone ? (
            <>
              <Phone className="w-3.5 h-3.5 text-royal-blue shrink-0" />
              <span>{r.phone}</span>
            </>
          ) : (
            <span className="text-gray-400 italic">No phone added</span>
          )}
        </div>
      ),
    },
    {
      header: 'College & Domain',
      key: 'college',
      render: (r) => (
        <div className="flex flex-col gap-1">
          <span className="text-xs font-semibold text-gray-800 flex items-center gap-1 truncate">
            <Building2 className="w-3.5 h-3.5 text-gray-400 shrink-0" />
            {r.college || 'General'}
          </span>
          <span className="text-[11px] text-gray-500 flex items-center gap-1 truncate">
            <GraduationCap className="w-3.5 h-3.5 text-gray-400 shrink-0" />
            {r.major || 'General'}
          </span>
        </div>
      ),
    },
    {
      header: 'Tenure & Status',
      key: 'tenure',
      render: (r) => {
        const active = isInternActive(r);
        const formatD = (d) => (d ? new Date(d).toLocaleDateString() : null);
        const startStr = formatD(r.start_date);
        const endStr = formatD(r.end_date);

        return (
          <div className="flex flex-col gap-1.5">
            <div>
              {active ? (
                <Badge variant="success" className="gap-1 font-semibold text-[10px]">
                  <CheckCircle2 className="w-3 h-3 text-emerald-600" /> Active
                </Badge>
              ) : (
                <Badge variant="danger" className="gap-1 font-semibold text-[10px]">
                  <Clock className="w-3 h-3 text-red-600" /> Tenure Ended
                </Badge>
              )}
            </div>
            <div className="text-[11px] text-gray-500 flex items-center gap-1 font-mono">
              <Calendar className="w-3 h-3 text-gray-400 shrink-0" />
              {startStr || endStr ? (
                <span>
                  {startStr || 'Start'} ➔ {endStr || 'Present'}
                </span>
              ) : (
                <span className="text-gray-400 italic">No dates specified</span>
              )}
            </div>
          </div>
        );
      },
    },
    {
      header: 'Actions',
      key: 'actions',
      render: (r) => (
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowMeetingModal(true)}
            className="p-1.5 text-emerald-700 bg-emerald-50 hover:bg-emerald-100 rounded-md transition-fast cursor-pointer flex items-center gap-1 font-medium text-xs border border-emerald-200"
            title="Schedule 1-on-1 Sync Meeting"
          >
            <Video className="w-3.5 h-3.5" />
            <span>Meet</span>
          </button>
          <button
            onClick={() => handleDeleteIntern(r.id, r.user?.full_name)}
            className="p-1.5 text-red-600 hover:text-red-800 hover:bg-red-50 rounded-md transition-fast cursor-pointer flex items-center gap-1 font-medium text-xs"
            title="Remove Intern"
          >
            <Trash2 className="w-3.5 h-3.5 text-red-500" />
            <span>Remove</span>
          </button>
        </div>
      ),
    },
  ];

  return (
    <DashboardLayout activePageTitle="My Interns">
      <div className="flex flex-col gap-6">
        {success && <Alert type="success" message={success} />}

        <DataTable
          columns={columns}
          data={interns}
          total={total}
          page={page}
          pageSize={10}
          onPageChange={setPage}
          searchValue={searchTerm}
          onSearchChange={handleSearchChange}
          searchPlaceholder="Search all interns across the company by name, email, college, domain, phone..."
          loading={loading}
          actions={
            <div className="flex items-center gap-2 flex-wrap sm:flex-nowrap">
              <Button
                variant="secondary"
                onClick={() => setShowMeetingModal(true)}
                className="gap-2 border-emerald-300 text-emerald-700 hover:bg-emerald-50"
              >
                <Video className="w-4 h-4" /> 1-on-1 Sync Meeting
              </Button>
              <Button
                variant="secondary"
                onClick={() => setShowBulkModal(true)}
                className="gap-2 border-blue-300 text-royal-blue hover:bg-blue-50"
              >
                <FileSpreadsheet className="w-4 h-4" /> Bulk CSV Import
              </Button>
              <Button
                variant="primary"
                onClick={() => {
                  setResumeData(null);
                  setActiveTab('manual');
                  setFormData(initialFormState);
                  setAvatarPreview('');
                  setShowModal(true);
                }}
                className="gap-2"
              >
                <Plus className="w-4 h-4" /> Register Intern
              </Button>
            </div>
          }
        />

        {/* Modal for Intern Registration (Manual + Resume Parsing) */}
        <Modal
          isOpen={showModal}
          onClose={() => {
            setShowModal(false);
            setResumeData(null);
          }}
          title="Register New Intern"
        >
          {error && <Alert type="error" message={error} />}

          {/* Mode Tabs */}
          <div className="flex border-b border-gray-200 mb-4">
            <button
              type="button"
              onClick={() => setActiveTab('manual')}
              className={`pb-2 px-4 text-sm font-semibold border-b-2 transition-fast ${activeTab === 'manual'
                ? 'border-royal-blue text-royal-blue'
                : 'border-transparent text-gray-400 hover:text-gray-600'
                }`}
            >
              Manual Registration Form
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('resume')}
              className={`pb-2 px-4 text-sm font-semibold border-b-2 transition-fast flex items-center gap-1.5 ${activeTab === 'resume'
                ? 'border-royal-blue text-royal-blue'
                : 'border-transparent text-gray-400 hover:text-gray-600'
                }`}
            >
              <Sparkles className="w-4 h-4 text-royal-blue" />
              Upload Resume (AI Auto-Fill)
            </button>
          </div>

          {activeTab === 'resume' ? (
            <div className="flex flex-col gap-4">
              <ResumeUploader onAnalysisComplete={handleResumeAnalysisComplete} />
              <div className="flex justify-end">
                <Button variant="secondary" onClick={() => setShowModal(false)}>
                  Cancel
                </Button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleRegisterIntern} className="flex flex-col gap-4">
              {resumeData && (
                <div className="p-2.5 bg-blue-50/70 border border-blue-200 rounded-lg text-xs text-blue-900 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-primary shrink-0" />
                  <span>
                    Fields auto-populated from parsed resume (Quality Score:{' '}
                    {resumeData.resume_quality?.score || 8.5}/10)
                  </span>
                </div>
              )}

              {/* Avatar / Candidate Image Upload & Preview */}
              <div className="flex items-center gap-4 p-3 bg-gray-50 border border-gray-200 rounded-xl">
                <div className="w-14 h-14 rounded-full overflow-hidden bg-gray-200 border-2 border-white shadow-sm shrink-0 flex items-center justify-center text-gray-400">
                  {avatarPreview ? (
                    <img
                      src={avatarPreview}
                      alt="Avatar Preview"
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <User className="w-7 h-7 text-gray-400" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <label className="block text-xs font-semibold text-gray-700 mb-1">
                    Candidate Profile Photo (Avatar)
                  </label>
                  <div className="flex items-center gap-2">
                    <label className="cursor-pointer inline-flex items-center gap-1.5 px-3 py-1.5 bg-white border border-gray-300 rounded-lg text-xs font-medium text-gray-700 hover:bg-gray-50 shadow-sm transition-fast">
                      <Upload className="w-3.5 h-3.5 text-royal-blue" />
                      <span>Upload Photo</span>
                      <input
                        type="file"
                        accept="image/png, image/jpeg, image/webp"
                        className="hidden"
                        onChange={handleAvatarFile}
                      />
                    </label>
                    {avatarPreview && (
                      <button
                        type="button"
                        onClick={() => {
                          setAvatarPreview('');
                          setFormData({ ...formData, avatar_url: '' });
                        }}
                        className="text-xs text-red-500 hover:underline"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                  <span className="text-[10px] text-gray-400 mt-1 block">
                    Supported: JPG, PNG, WebP (Max 2MB)
                  </span>
                </div>
              </div>

              {/* First Name & Last Name */}
              <div className="grid grid-cols-2 gap-3">
                <FormField label="First Name" required>
                  <Input
                    value={formData.first_name}
                    onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
                    placeholder="e.g. Rahul"
                    required
                  />
                </FormField>
                <FormField label="Last Name" required>
                  <Input
                    value={formData.last_name}
                    onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
                    placeholder="e.g. Sharma"
                    required
                  />
                </FormField>
              </div>

              {/* Email & Initial Password */}
              <div className="grid grid-cols-2 gap-3">
                <FormField label="Email Address" required>
                  <Input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    placeholder="rahul.sharma@example.com"
                    required
                  />
                </FormField>
                <FormField label="Initial Password" required>
                  <Input
                    type="password"
                    value={formData.password}
                    onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                    placeholder="Min 8 characters"
                    required
                  />
                </FormField>
              </div>

              {/* Contact Number */}
              <FormField label="Contact Details (Phone Number)">
                <Input
                  type="tel"
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="+91 98765 43210"
                />
              </FormField>

              {/* College & Major */}
              <div className="grid grid-cols-2 gap-3">
                <FormField label="College / University" required>
                  <Input
                    value={formData.college}
                    onChange={(e) => setFormData({ ...formData, college: e.target.value })}
                    placeholder="e.g. IIT Bombay"
                    required
                  />
                </FormField>
                <FormField label="Major / Domain" required>
                  <Input
                    value={formData.major}
                    onChange={(e) => setFormData({ ...formData, major: e.target.value })}
                    placeholder="e.g. Computer Science / React"
                    required
                  />
                </FormField>
              </div>

              {/* Tenure Dates: Start Date & End Date */}
              <div className="grid grid-cols-2 gap-3">
                <FormField label="Start Date">
                  <Input
                    type="date"
                    value={formData.start_date}
                    onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
                  />
                </FormField>
                <FormField label="End Date">
                  <Input
                    type="date"
                    value={formData.end_date}
                    onChange={(e) => setFormData({ ...formData, end_date: e.target.value })}
                  />
                </FormField>
              </div>

              <div className="flex items-center justify-end gap-3 mt-4 border-t border-gray-100 pt-3">
                <Button variant="secondary" onClick={() => setShowModal(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary">
                  Register Intern
                </Button>
              </div>
            </form>
          )}
        </Modal>

        {/* 📹 1-on-1 Google Meet Sync Modal */}
        <ScheduleMeetingModal
          isOpen={showMeetingModal}
          onClose={() => setShowMeetingModal(false)}
          interns={interns}
        />

        {/* 📄 Bulk CSV Intern Registration Modal */}
        <BulkInternImportModal
          isOpen={showBulkModal}
          onClose={() => setShowBulkModal(false)}
          onImportSuccess={() => {
            fetchInterns();
            setSuccess('🎉 Bulk CSV intern registration completed successfully!');
          }}
        />
      </div>
    </DashboardLayout>
  );
};
