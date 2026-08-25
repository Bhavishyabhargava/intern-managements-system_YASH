import React from 'react';
import { Sparkles, Clock, CheckCircle, AlertTriangle } from 'lucide-react';

export const AITaskDifficultyBadge = ({ prediction, loading }) => {
  if (loading) {
    return (
      <div className="flex items-center gap-2 px-3 py-1.5 bg-blue-50 border border-blue-200 text-primary rounded-lg text-xs animate-pulse">
        <Sparkles className="w-3.5 h-3.5 animate-spin" />
        <span>AI analyzing task complexity...</span>
      </div>
    );
  }

  if (!prediction) return null;

  const { complexity, estimated_hours, reasoning, suggested_skills } = prediction;

  const colorConfig = {
    EASY: {
      bg: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      badge: 'bg-emerald-600',
    },
    MEDIUM: {
      bg: 'bg-amber-50 text-amber-700 border-amber-200',
      badge: 'bg-amber-600',
    },
    HARD: {
      bg: 'bg-orange-50 text-orange-700 border-orange-200',
      badge: 'bg-orange-600',
    },
    EXPERT: {
      bg: 'bg-rose-50 text-rose-700 border-rose-200',
      badge: 'bg-rose-600',
    },
  }[complexity] || {
    bg: 'bg-blue-50 text-blue-700 border-blue-200',
    badge: 'bg-blue-600',
  };

  return (
    <div className={`p-3.5 rounded-xl border ${colorConfig.bg} flex flex-col gap-2 transition-all duration-300`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="p-1 rounded-md bg-white shadow-xs">
            <Sparkles className="w-4 h-4 text-primary" />
          </span>
          <span className="font-semibold text-xs uppercase tracking-wider">AI Complexity Assessment</span>
        </div>
        <div className="flex items-center gap-2">
          <span className={`px-2 py-0.5 text-white text-xs font-bold rounded-full ${colorConfig.badge}`}>
            {complexity}
          </span>
          <span className="flex items-center gap-1 text-xs font-medium bg-white px-2 py-0.5 rounded-full border border-gray-200 text-gray-700">
            <Clock className="w-3 h-3 text-gray-500" />
            {estimated_hours} hrs est.
          </span>
        </div>
      </div>

      {reasoning && (
        <p className="text-xs opacity-90 leading-relaxed">
          {reasoning}
        </p>
      )}

      {suggested_skills && suggested_skills.length > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-1">
          {suggested_skills.map((skill, idx) => (
            <span
              key={idx}
              className="px-2 py-0.5 bg-white text-gray-700 text-[11px] rounded-md border border-gray-200 font-medium"
            >
              {skill}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};
