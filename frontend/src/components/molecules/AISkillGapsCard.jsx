import React from 'react';
import { Target, BookOpen, CheckCircle2, AlertTriangle, Clock, Sparkles, ArrowRight, UploadCloud, RefreshCw } from 'lucide-react';
import { Button } from '../atoms/Button';

export const AISkillGapsCard = ({ data, skillGapData, loading, onTriggerAnalysis }) => {
  const currentData = skillGapData || data;

  if (loading) {
    return (
      <div className="bg-white border border-gray-200 rounded-2xl p-8 shadow-xs flex flex-col items-center justify-center min-h-[220px] gap-3">
        <div className="p-3 bg-indigo-50 text-royal-blue rounded-2xl animate-spin">
          <Sparkles className="w-6 h-6 text-royal-blue" />
        </div>
        <p className="text-sm font-bold text-gray-900">Gemini AI is analyzing your resume & extracting skills...</p>
        <p className="text-xs text-gray-500">Generating readiness score and personalized roadmap...</p>
      </div>
    );
  }

  // If no analysis performed yet, display an interactive AI Career banner
  if (!currentData) {
    return (
      <div className="bg-gradient-to-br from-indigo-900 via-slate-900 to-indigo-950 text-white rounded-2xl p-6 sm:p-7 shadow-md border border-indigo-800/40 relative overflow-hidden flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
        {/* Background decorative glow */}
        <div className="absolute -right-10 -bottom-10 w-48 h-48 bg-royal-blue/20 rounded-full blur-2xl pointer-events-none" />

        <div className="flex items-start gap-4 max-w-2xl relative z-10">
          <div className="p-3.5 bg-royal-blue/30 border border-blue-400/30 rounded-2xl shrink-0 text-blue-300 shadow-inner">
            <Sparkles className="w-6 h-6 text-blue-300" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="text-lg font-extrabold text-white">AI Skill Gap & Career Roadmap Analyzer</h3>
              <span className="px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-300 border border-blue-400/30 text-[10px] font-bold">
                Powered by Gemini AI
              </span>
            </div>
            <p className="text-xs sm:text-sm text-indigo-200 mt-1.5 leading-relaxed">
              Upload your resume (PDF/Image) to extract verified skills, calculate your engineering role readiness score, and receive a personalized step-by-step learning roadmap!
            </p>
          </div>
        </div>

        <div className="relative z-10 shrink-0 w-full sm:w-auto">
          <Button
            variant="primary"
            onClick={onTriggerAnalysis}
            className="w-full sm:w-auto gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 shadow-md font-bold text-xs py-3 px-5"
          >
            <Sparkles className="w-4 h-4 text-white" />
            <span>Analyze My Resume with AI</span>
            <ArrowRight className="w-4 h-4" />
          </Button>
        </div>
      </div>
    );
  }

  const {
    readiness_percentage,
    matching_skills,
    matched_skills,
    critical_missing_skills,
    learning_roadmap,
    overall_recommendation,
  } = currentData;

  const validMatched = matching_skills || matched_skills || [];
  const validMissing = critical_missing_skills || [];
  const validRoadmap = learning_roadmap || [];

  return (
    <div className="bg-white border border-gray-200 rounded-2xl p-6 shadow-xs flex flex-col gap-6 animate-fade-in">
      {/* Header with Readiness Score and Re-analyze action */}
      <div className="flex items-start sm:items-center justify-between flex-wrap gap-4 border-b border-gray-100 pb-5">
        <div className="flex items-center gap-3">
          <div className="p-3 bg-indigo-50 text-royal-blue rounded-2xl shrink-0 border border-indigo-100">
            <Target className="w-6 h-6 text-royal-blue" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-extrabold text-gray-900 text-lg">AI Skill Gap & Career Roadmap</h3>
              <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[10px] font-bold border border-emerald-200">
                Verified
              </span>
            </div>
            <p className="text-xs text-gray-500 mt-0.5">{overall_recommendation}</p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Readiness Score Pill */}
          <div className="flex items-center gap-2 bg-gradient-to-r from-indigo-50 to-blue-50 px-4 py-2 rounded-xl border border-indigo-200 shadow-2xs">
            <span className="text-xs font-bold text-gray-600">Role Readiness:</span>
            <span className="text-lg font-black text-royal-blue">{readiness_percentage}%</span>
          </div>

          {onTriggerAnalysis && (
            <Button
              variant="secondary"
              size="sm"
              onClick={onTriggerAnalysis}
              className="gap-1.5 text-xs font-semibold border-gray-300 hover:bg-gray-50 text-gray-700"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Re-analyze</span>
            </Button>
          )}
        </div>
      </div>

      {/* Skills Match Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
        {/* Matched Skills */}
        <div className="p-4 bg-emerald-50/60 rounded-xl border border-emerald-200 flex flex-col gap-2.5">
          <div className="flex items-center justify-between">
            <span className="font-bold text-emerald-900 flex items-center gap-1.5 text-xs">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>Matched Skills on Resume ({validMatched.length})</span>
            </span>
            <span className="text-[10px] font-bold text-emerald-700 bg-emerald-100/80 px-2 py-0.5 rounded">
              Verified
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5 pt-1">
            {validMatched.length === 0 ? (
              <span className="text-emerald-700 italic text-[11px]">No exact matching skills detected.</span>
            ) : (
              validMatched.map((s, idx) => (
                <span
                  key={idx}
                  className="px-2.5 py-1 bg-white text-emerald-800 rounded-lg font-bold text-xs border border-emerald-200 shadow-2xs"
                >
                  ✓ {s}
                </span>
              ))
            )}
          </div>
        </div>

        {/* Missing Skills */}
        <div className="p-4 bg-rose-50/60 rounded-xl border border-rose-200 flex flex-col gap-2.5">
          <div className="flex items-center justify-between">
            <span className="font-bold text-rose-900 flex items-center gap-1.5 text-xs">
              <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
              <span>Critical Skill Gaps ({validMissing.length})</span>
            </span>
            <span className="text-[10px] font-bold text-rose-700 bg-rose-100/80 px-2 py-0.5 rounded">
              Needs Focus
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5 pt-1">
            {validMissing.length === 0 ? (
              <span className="text-rose-700 italic text-[11px]">Great job! No major skill gaps found.</span>
            ) : (
              validMissing.map((s, idx) => (
                <span
                  key={idx}
                  className="px-2.5 py-1 bg-white text-rose-800 rounded-lg font-bold text-xs border border-rose-200 shadow-2xs"
                >
                  ⚡ {s}
                </span>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Structured Learning Roadmap */}
      {validRoadmap.length > 0 && (
        <div className="flex flex-col gap-3 pt-2">
          <span className="text-xs font-extrabold text-gray-900 uppercase tracking-wider flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-royal-blue" />
            <span>Recommended AI Learning Roadmap</span>
          </span>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {validRoadmap.map((item, idx) => (
              <div
                key={idx}
                className="p-4 bg-gray-50/80 border border-gray-200 rounded-xl text-xs flex flex-col justify-between gap-2.5 hover:border-royal-blue/30 transition-fast"
              >
                <div className="flex items-center justify-between border-b border-gray-200/80 pb-2">
                  <span className="font-bold text-gray-900 text-xs sm:text-sm">{item.skill_name}</span>
                  <span className="flex items-center gap-1 text-[11px] text-indigo-700 font-bold bg-indigo-50 px-2 py-0.5 rounded border border-indigo-100">
                    <Clock className="w-3 h-3 text-indigo-500" /> ~{item.estimated_learning_hours} hrs
                  </span>
                </div>
                <div className="flex flex-col gap-1 text-gray-600 text-[11px]">
                  {item.recommended_topics?.map((topic, tIdx) => (
                    <span key={tIdx} className="truncate text-gray-700">
                      • {topic}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
