import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authService } from '../../services/authService';
import { Button } from '../../components/atoms/Button';
import { Input } from '../../components/atoms/Input';
import { FormField } from '../../components/molecules/FormField';
import { Alert } from '../../components/molecules/Alert';
import { Eye, EyeOff } from 'lucide-react';

export const RegisterPage = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    full_name: '',
    role: 'INTERN',
    department: '',
    phone: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);
    try {
      const res = await authService.register(formData);
      if (formData.role === 'MANAGER') {
        setSuccess('Account created! Pending Admin approval before login.');
      } else {
        setSuccess('Account created successfully! Redirecting to login...');
        setTimeout(() => navigate('/login'), 1500);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg bg-white border border-gray-200 rounded-lg shadow-md p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-extrabold text-royal-blue tracking-tight mb-2">
            Create Account
          </h1>
          <p className="text-sm text-gray-600">Register for the Intern Management System</p>
        </div>

        {error && <Alert type="error" message={error} />}
        {success && <Alert type="success" message={success} />}

        <form onSubmit={handleSubmit} className="flex flex-col gap-5">
          <FormField label="Full Name" required>
            <Input
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
              placeholder="Alex Johnson"
              required
            />
          </FormField>

          <FormField label="Email Address" required helperText="Must be unique">
            <Input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              placeholder="alex@example.com"
              required
            />
          </FormField>

          <FormField label="Password" required helperText="8+ chars, uppercase, lowercase, number, special char">
            <div className="relative">
              <Input
                type={showPassword ? 'text' : 'password'}
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                placeholder="••••••••"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-3.5 text-gray-400 hover:text-gray-600"
              >
                {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
              </button>
            </div>
          </FormField>

          <FormField label="Select Role" required>
            <div className="flex items-center gap-6 mt-1">
              <label className="flex items-center gap-2 cursor-pointer font-medium text-sm text-gray-700">
                <input
                  type="radio"
                  name="role"
                  value="INTERN"
                  checked={formData.role === 'INTERN'}
                  onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                  className="text-royal-blue focus:ring-royal-blue"
                />
                Intern
              </label>
              <label className="flex items-center gap-2 cursor-pointer font-medium text-sm text-gray-700">
                <input
                  type="radio"
                  name="role"
                  value="MANAGER"
                  checked={formData.role === 'MANAGER'}
                  onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                  className="text-royal-blue focus:ring-royal-blue"
                />
                Manager <span className="text-xs text-gray-400">(Requires Admin Approval)</span>
              </label>
            </div>
          </FormField>

          {formData.role === 'MANAGER' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField label="Department">
                <Input
                  value={formData.department}
                  onChange={(e) => setFormData({ ...formData, department: e.target.value })}
                  placeholder="Engineering"
                />
              </FormField>
              <FormField label="Phone Number">
                <Input
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="+1-555-0199"
                />
              </FormField>
            </div>
          )}

          <Button type="submit" variant="primary" fullWidth disabled={loading}>
            {loading ? 'Creating Account...' : 'Register'}
          </Button>
        </form>

        <div className="mt-8 text-center text-xs text-gray-600">
          Already have an account?{' '}
          <Link to="/login" className="font-semibold text-royal-blue hover:underline">
            Sign in
          </Link>
        </div>
      </div>
    </div>
  );
};
