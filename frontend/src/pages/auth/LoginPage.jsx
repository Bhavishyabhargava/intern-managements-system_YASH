import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Button } from '../../components/atoms/Button';
import { Input } from '../../components/atoms/Input';
import { FormField } from '../../components/molecules/FormField';
import { Alert } from '../../components/molecules/Alert';
import { Eye, EyeOff, Sparkles, CheckCircle2, ShieldCheck, ArrowRight, Loader2 } from 'lucide-react';

export const LoginPage = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [loginSuccessUser, setLoginSuccessUser] = useState(null);
  const [isTransitioning, setIsTransitioning] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const user = await login(email, password);
      setLoginSuccessUser(user);
      setIsTransitioning(true);

      // Silky smooth transition sequence
      setTimeout(() => {
        if (user.role === 'ADMIN') navigate('/admin/dashboard');
        else if (user.role === 'MANAGER') navigate('/manager/dashboard');
        else navigate('/intern/dashboard');
      }, 950);
    } catch (err) {
      setError(err.response?.data?.message || 'Invalid email or password. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-[#0B132B] to-[#1C2541] flex items-center justify-center p-4 relative overflow-hidden select-none">
      {/* Dynamic Ambient Background Glows */}
      <div className="absolute -top-40 -left-40 w-96 h-96 bg-blue-600/20 rounded-full blur-[100px] pointer-events-none" />
      <div className="absolute -bottom-40 -right-40 w-96 h-96 bg-indigo-600/20 rounded-full blur-[100px] pointer-events-none" />
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-royal-blue/10 rounded-full blur-[120px] pointer-events-none" />

      {/* Grid Pattern Mesh */}
      <div
        className="absolute inset-0 opacity-[0.03] pointer-events-none"
        style={{
          backgroundImage: `radial-gradient(#ffffff 1.2px, transparent 1.2px)`,
          backgroundSize: '24px 24px',
        }}
      />

      {/* Main Login Card with smooth scale/fade on transition */}
      <div
        className={`w-full max-w-md bg-white/95 backdrop-blur-xl border border-white/40 rounded-3xl shadow-2xl p-8 sm:p-10 relative z-10 transition-all duration-700 ${
          isTransitioning ? 'scale-95 opacity-0 blur-sm' : 'scale-100 opacity-100'
        }`}
      >
        {/* Brand Header */}
        <div className="text-center mb-7">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-tr from-blue-600 to-indigo-600 text-white shadow-lg shadow-blue-500/25 mb-3.5 border border-white/20">
            <span className="font-black text-xl tracking-wider">IMS</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-gray-900 tracking-tight">
            Welcome Back
          </h1>
          <p className="text-xs sm:text-sm text-gray-500 font-medium mt-1">
            Sign in to access your enterprise workspace
          </p>
        </div>

        {error && <Alert type="error" message={error} />}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <FormField label="Work Email Address" required>
            <Input
              type="email"
              placeholder="e.g. intern@yash.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              disabled={loading || isTransitioning}
              required
              className="py-2.5 px-3.5 text-sm"
            />
          </FormField>

          <FormField label="Password" required>
            <div className="relative">
              <Input
                type={showPassword ? 'text' : 'password'}
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                disabled={loading || isTransitioning}
                required
                className="py-2.5 px-3.5 text-sm pr-10"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-3.5 text-gray-400 hover:text-gray-600 transition-fast"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </FormField>

          <div className="flex items-center justify-between text-xs pt-1">
            <label className="flex items-center gap-2 cursor-pointer text-gray-600 font-medium">
              <input
                type="checkbox"
                defaultChecked
                className="rounded border-gray-300 text-royal-blue focus:ring-royal-blue w-3.5 h-3.5"
              />
              <span>Remember me</span>
            </label>
            <span className="text-royal-blue font-bold hover:underline cursor-pointer">
              Forgot password?
            </span>
          </div>

          <Button
            type="submit"
            variant="primary"
            fullWidth
            disabled={loading || isTransitioning}
            className="py-3 mt-2 font-extrabold text-sm shadow-md shadow-blue-600/20 gap-2 transition-all"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin text-white" />
                <span>Verifying Credentials...</span>
              </>
            ) : (
              <>
                <span>Sign In to Portal</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </Button>
        </form>

        <div className="mt-7 pt-5 border-t border-gray-100 text-center text-xs text-gray-500 font-medium">
          Don't have an account?{' '}
          <Link to="/register" className="font-extrabold text-royal-blue hover:underline">
            Register new profile
          </Link>
        </div>
      </div>

      {/* Silky Smooth Fullscreen Transition Overlay on Successful Login */}
      {isTransitioning && (
        <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#070b14]/90 backdrop-blur-2xl text-white transition-opacity duration-500 animate-in fade-in zoom-in-95">
          <div className="flex flex-col items-center text-center max-w-sm px-6">
            <div className="w-20 h-20 rounded-3xl bg-gradient-to-tr from-emerald-500 to-teal-400 text-white flex items-center justify-center mb-5 shadow-2xl shadow-emerald-500/30 animate-bounce">
              <CheckCircle2 className="w-10 h-10 stroke-[2.5]" />
            </div>

            <span className="text-xs font-black tracking-widest uppercase text-emerald-400 mb-1.5 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5" />
              Authentication Successful
            </span>

            <h2 className="text-2xl sm:text-3xl font-black tracking-tight text-white mb-1">
              Welcome back, {loginSuccessUser?.full_name?.split(' ')[0] || 'User'}!
            </h2>

            <p className="text-xs text-gray-400 font-medium mb-6">
              Launching your {loginSuccessUser?.role || 'User'} Dashboard Workspace...
            </p>

            {/* Smooth glowing mini-loader */}
            <div className="w-48 bg-gray-800 rounded-full h-1.5 overflow-hidden relative">
              <div className="h-full bg-gradient-to-r from-blue-500 via-teal-400 to-emerald-400 rounded-full animate-pulse w-full" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
