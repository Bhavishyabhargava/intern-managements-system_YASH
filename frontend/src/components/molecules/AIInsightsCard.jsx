import React from 'react';
import { Sparkles, TrendingUp, CheckCircle, AlertCircle, ArrowUpRight, Award } from 'lucide-react';

export const AIInsightsCard = ({ insights, loading, onRefresh }) => {
  if (loading) {
    return (
      <div className="bg-white border border-gray-100 rounded-2xl p-6 shadow-sm flex flex-col items-center justify-center min-h-[220px] gap-3 text-center animate-pulse">
        <div className="p-3 bg-blue-50 text-primary rounded-xl">
          <Sparkles className="w-6 h-6 animate-spin" />
        </div>
        <p className="text-sm font-semibold text-gray-700">AI is evaluating performance metrics...</p>
        <p className="text-xs text-gray-400">Analyzing completion velocity, attendance regularity & task progress</p>
      </div>
    );
  }

  if (!insights) return null;

  const { performance_rating, performance_score, velocity_assessment, strengths, areas_for_growth, manager_action_items, personalized_feedback } = insights;

  const ratingColors = {
    EXCELLENT: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    GOOD: 'bg-blue-100 text-blue-800 border-blue-300',
    AVERAGE: 'bg-amber-100 text-amber-800 border-amber-300',
    NEEDS_ATTENTION: 'bg-rose-100 text-rose-800 border-rose-300',
  }[performance_rating] || 'bg-blue-100 text-blue-800 border-blue-300';

  return (
    <div className="bg-gradient-to-br from-white to-blue-50/30 border border-blue-100 rounded-2xl p-6 shadow-sm flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="p-2 bg-primary/10 text-primary rounded-xl">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-gray-900 text-base">AI Performance Insights</h3>
            <p className="text-xs text-gray-500">{velocity_assessment}</p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span className={`px-3 py-1 text-xs font-bold rounded-full border ${ratingColors}`}>
            {performance_rating.replace('_', ' ')}
          </span>
          <div className="flex flex-col items-end">
            <span className="text-2xl font-black text-gray-900 leading-none">{performance_score}</span>
            <span className="text-[10px] text-gray-400 font-semibold uppercase">Score / 100</span>
          </div>
        </div>
      </div>

      {/* Strengths & Growth Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Strengths */}
        <div className="p-3.5 bg-emerald-50/60 border border-emerald-100 rounded-xl flex flex-col gap-2">
          <span className="text-xs font-bold text-emerald-800 flex items-center gap-1.5">
            <CheckCircle className="w-3.5 h-3.5 text-emerald-600" /> Key Strengths
          </span>
          <ul className="flex flex-col gap-1.5 text-xs text-emerald-900/90">
            {strengths?.map((s, i) => (
              <li key={i} className="flex items-start gap-1.5">
                <span className="text-emerald-500 mt-0.5">•</span>
                <span>{s}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Growth Areas */}
        <div className="p-3.5 bg-amber-50/60 border border-amber-100 rounded-xl flex flex-col gap-2">
          <span className="text-xs font-bold text-amber-800 flex items-center gap-1.5">
            <TrendingUp className="w-3.5 h-3.5 text-amber-600" /> Growth & Opportunities
          </span>
          <ul className="flex flex-col gap-1.5 text-xs text-amber-900/90">
            {areas_for_growth?.map((g, i) => (
              <li key={i} className="flex items-start gap-1.5">
                <span className="text-amber-500 mt-0.5">•</span>
                <span>{g}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Manager Action Items */}
      {manager_action_items && manager_action_items.length > 0 && (
        <div className="p-3 bg-white border border-gray-200/80 rounded-xl text-xs flex flex-col gap-1.5">
          <span className="font-bold text-gray-800 text-[11px] uppercase tracking-wide">
            Recommended Manager Action Items:
          </span>
          <div className="flex flex-wrap gap-2">
            {manager_action_items.map((item, idx) => (
              <span key={idx} className="px-2.5 py-1 bg-gray-50 border border-gray-200 rounded-md text-gray-700 font-medium">
                👉 {item}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Feedback Quote */}
      {personalized_feedback && (
        <p className="text-xs text-gray-600 italic bg-blue-50/50 p-3 rounded-lg border-l-3 border-primary">
          "{personalized_feedback}"
        </p>
      )}
    </div>
  );
};
