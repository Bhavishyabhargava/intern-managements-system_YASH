import React, { useState, useEffect } from 'react';
import { Sparkles, ShieldCheck, Zap, Activity, Cpu, CheckCircle2, Lock } from 'lucide-react';

const LOADING_STAGES = [
  { progress: 18, text: 'Initializing Secure IMS Framework & Encrypted Core...', icon: ShieldCheck },
  { progress: 42, text: 'Connecting to Yash Technologies Enterprise Network...', icon: Activity },
  { progress: 68, text: 'Loading AI Neural Skill Gap & Resume Intelligence...', icon: Cpu },
  { progress: 88, text: 'Synchronizing Attendance, Daily Work Logs & Portal Data...', icon: Zap },
  { progress: 100, text: 'Workspace Initialized! Welcome to IMS AI...', icon: CheckCircle2 },
];

export const AppLaunchScreen = ({ onComplete }) => {
  const [progress, setProgress] = useState(0);
  const [currentStageIndex, setCurrentStageIndex] = useState(0);
  const [isFadingOut, setIsFadingOut] = useState(false);

  useEffect(() => {
    const totalDuration = 2600; // 2.6 seconds smooth launch sequence
    const intervalTime = 30;
    const increment = 100 / (totalDuration / intervalTime);

    const timer = setInterval(() => {
      setProgress((prev) => {
        const next = Math.min(prev + increment + Math.random() * 1.5, 100);

        // Update stage based on progress
        if (next >= 88) {
          setCurrentStageIndex(4);
        } else if (next >= 65) {
          setCurrentStageIndex(3);
        } else if (next >= 40) {
          setCurrentStageIndex(2);
        } else if (next >= 18) {
          setCurrentStageIndex(1);
        } else {
          setCurrentStageIndex(0);
        }

        if (next >= 100) {
          clearInterval(timer);
          setTimeout(() => {
            setIsFadingOut(true);
            setTimeout(() => {
              onComplete?.();
            }, 600); // 600ms fade-out transition
          }, 350);
          return 100;
        }
        return next;
      });
    }, intervalTime);

    return () => clearInterval(timer);
  }, [onComplete]);

  const currentStage = LOADING_STAGES[currentStageIndex];
  const StageIcon = currentStage.icon;

  return (
    <div
      className={`fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#070b14] text-white overflow-hidden transition-all duration-700 select-none ${
        isFadingOut ? 'opacity-0 scale-105 pointer-events-none' : 'opacity-100 scale-100'
      }`}
    >
      {/* Dynamic Ambient Background Glows */}
      <div className="absolute -top-32 -left-32 w-96 h-96 bg-blue-600/20 rounded-full blur-3xl animate-pulse" />
      <div className="absolute -bottom-32 -right-32 w-96 h-96 bg-indigo-600/20 rounded-full blur-3xl animate-pulse delay-1000" />
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[550px] h-[550px] bg-royal-blue/10 rounded-full blur-[120px] pointer-events-none" />

      {/* Subtle Matrix Background Grid Pattern */}
      <div
        className="absolute inset-0 opacity-[0.04] pointer-events-none"
        style={{
          backgroundImage: `radial-gradient(#ffffff 1px, transparent 1px)`,
          backgroundSize: '24px 24px',
        }}
      />

      <div className="relative z-10 flex flex-col items-center max-w-md w-full px-6 text-center">
        {/* Animated Brand Emblem & Pulsating Core */}
        <div className="relative mb-8 flex items-center justify-center">
          {/* Outer Pulsing Rotating Glow Ring */}
          <div
            className="absolute w-28 h-28 rounded-3xl bg-gradient-to-tr from-blue-600 via-indigo-500 to-cyan-400 opacity-30 animate-spin blur-md"
            style={{ animationDuration: '6s' }}
          />

          {/* Inner Glass Container */}
          <div className="relative w-24 h-24 rounded-2xl bg-gradient-to-br from-gray-900/90 to-blue-950/90 border border-blue-500/30 p-0.5 shadow-2xl backdrop-blur-xl flex items-center justify-center group">
            <div className="w-full h-full rounded-[14px] bg-[#0c1222] flex flex-col items-center justify-center relative overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-tr from-blue-600/20 to-transparent" />
              <div className="relative flex items-center justify-center">
                <span className="text-2xl font-black tracking-wider bg-gradient-to-r from-blue-400 via-indigo-200 to-cyan-300 bg-clip-text text-transparent">
                  IMS
                </span>
                <Sparkles className="w-4 h-4 text-cyan-400 absolute -top-2 -right-3 animate-bounce" />
              </div>
              <span className="text-[9px] font-extrabold text-blue-400 tracking-widest uppercase mt-0.5">
                AI Powered
              </span>
            </div>
          </div>
        </div>

        {/* Title & Organization Subtitle */}
        <h1 className="text-2xl sm:text-3xl font-black tracking-tight text-white mb-1.5 flex items-center justify-center gap-2">
          <span>Intern Management System</span>
        </h1>
        <p className="text-xs font-medium text-gray-400 tracking-wide uppercase mb-8 flex items-center gap-1.5">
          <span className="inline-block w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
          <span>YASH Technologies Enterprise Suite</span>
        </p>

        {/* Progress Bar Container */}
        <div className="w-full bg-gray-900/80 border border-gray-800 rounded-full h-3 p-0.5 mb-4 shadow-inner relative overflow-hidden">
          <div
            className="h-full rounded-full bg-gradient-to-r from-blue-500 via-indigo-500 to-cyan-400 transition-all duration-100 ease-out shadow-[0_0_12px_rgba(59,130,246,0.6)]"
            style={{ width: `${progress}%` }}
          />
        </div>

        {/* Dynamic Status Text & Percentage */}
        <div className="w-full flex items-center justify-between text-xs text-gray-400 mb-6">
          <div className="flex items-center gap-2 text-left truncate mr-2">
            <StageIcon className="w-3.5 h-3.5 text-cyan-400 shrink-0 animate-pulse" />
            <span className="truncate text-gray-300 font-medium">{currentStage.text}</span>
          </div>
          <span className="font-mono font-bold text-cyan-400 shrink-0 text-sm">
            {Math.round(progress)}%
          </span>
        </div>

        {/* Security & Compliance Footer Tag */}
        <div className="flex items-center gap-2 py-1 px-3 rounded-full bg-blue-950/40 border border-blue-800/30 text-[11px] text-gray-400">
          <Lock className="w-3 h-3 text-blue-400" />
          <span>End-to-End Encrypted Enterprise Session</span>
        </div>
      </div>
    </div>
  );
};
