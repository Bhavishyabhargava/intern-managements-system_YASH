import React, { useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { Card } from '../../components/molecules/Card';
import { Button } from '../../components/atoms/Button';
import { Badge } from '../../components/atoms/Badge';
import { ResumeSkillGapUploader } from '../../components/molecules/ResumeSkillGapUploader';
import {
  Sparkles,
  Target,
  BookOpen,
  CheckCircle2,
  AlertTriangle,
  Clock,
  RefreshCw,
  Award,
  Layers,
  ArrowRight,
  TrendingUp,
  BrainCircuit,
  FileText,
} from 'lucide-react';

export const SkillGapPage = () => {
  const [showModal, setShowModal] = useState(false);
  const [skillGapData, setSkillGapData] = useState(() => {
    try {
      const cached = localStorage.getItem('intern_skill_gap_analysis');
      return cached ? JSON.parse(cached) : null;
    } catch (e) {
      return null;
    }
  });

  const handleAnalysisComplete = (data) => {
    if (!data) return;
    const mapped = {
      readiness_percentage: data.readiness_percentage || 0,
      matching_skills: data.matched_skills || data.matching_skills || [],
      matched_skills: data.matched_skills || data.matching_skills || [],
      critical_missing_skills: data.critical_missing_skills || [],
      learning_roadmap: data.learning_roadmap || [],
      overall_recommendation: `Resume Analysis for ${data.target_role || 'Target Role'}: ${data.overall_recommendation || 'Skills extracted and verified.'}`,
      target_role: data.target_role,
      resume_quality_score: data.resume_quality_score || 8.5,
    };
    setSkillGapData(mapped);
    try {
      localStorage.setItem('intern_skill_gap_analysis', JSON.stringify(mapped));
    } catch (e) {
      console.error('Failed to cache skill gap data', e);
    }
  };

  const matched = skillGapData?.matching_skills || skillGapData?.matched_skills || [];
  const missing = skillGapData?.critical_missing_skills || [];
  const roadmap = skillGapData?.learning_roadmap || [];
  const readiness = skillGapData?.readiness_percentage || 0;

  return (
    <DashboardLayout activePageTitle="AI Skill Gap & Career Roadmap">
      <div className="flex flex-col gap-6">
        {/* Page Header */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-2xl font-extrabold text-gray-900">AI Skill Gap & Career Roadmap</h1>
              <span className="px-2.5 py-0.5 rounded-full bg-indigo-50 text-royal-blue text-xs font-bold border border-indigo-200 flex items-center gap-1">
                <Sparkles className="w-3 h-3 text-royal-blue" />
                <span>Gemini AI Engine</span>
              </span>
            </div>
            <p className="text-sm text-gray-500 mt-1">
              Extract resume skills, benchmark role readiness, and follow personalized learning roadmaps
            </p>
          </div>

          <Button
            variant="primary"
            onClick={() => setShowModal(true)}
            className="gap-2 shadow-xs font-bold text-xs"
          >
            <Sparkles className="w-4 h-4" />
            <span>{skillGapData ? 'Re-analyze Resume' : 'Analyze My Resume with AI'}</span>
          </Button>
        </div>

        {/* If no analysis performed yet */}
        {!skillGapData ? (
          <Card hover={false} className="bg-gradient-to-br from-indigo-950 via-slate-900 to-indigo-900 text-white p-8 rounded-2xl border border-indigo-800/40 text-center flex flex-col items-center justify-center gap-4 py-16">
            <div className="p-4 bg-royal-blue/30 rounded-2xl border border-blue-400/30 text-blue-300">
              <BrainCircuit className="w-12 h-12 text-blue-300 animate-pulse" />
            </div>
            <div className="max-w-md">
              <h3 className="text-xl font-black text-white">No Resume Analyzed Yet</h3>
              <p className="text-xs text-indigo-200 mt-2 leading-relaxed">
                Upload your resume (PDF or image) to let Gemini AI extract your technical competencies, measure your engineering readiness percentage, and generate a customized sprint learning roadmap.
              </p>
            </div>
            <Button
              variant="primary"
              onClick={() => setShowModal(true)}
              className="gap-2 mt-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 font-bold text-sm py-3 px-6 shadow-md"
            >
              <FileText className="w-4 h-4" />
              <span>Upload Resume (PDF / Image)</span>
            </Button>
          </Card>
        ) : (
          <div className="flex flex-col gap-6">
            {/* Top Overview Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Readiness Score Card */}
              <Card hover={false} className="bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white p-6 rounded-2xl border border-indigo-800/40 flex flex-col justify-between">
                <div className="flex items-center justify-between border-b border-indigo-800/60 pb-3">
                  <span className="text-xs font-bold text-indigo-300 uppercase tracking-wider">Role Readiness</span>
                  <Award className="w-5 h-5 text-emerald-400" />
                </div>
                <div className="py-4 flex items-center justify-between">
                  <div>
                    <span className="text-4xl font-black text-white">{readiness}%</span>
                    <span className="text-xs text-emerald-400 block font-semibold mt-1">
                      {readiness >= 75 ? 'Strong Candidate Fit' : readiness >= 50 ? 'Moderate Fit - Upskilling Recommended' : 'Early Stage - Follow Roadmap'}
                    </span>
                  </div>
                  <div className="w-16 h-16 rounded-full border-4 border-indigo-500/30 border-t-emerald-400 flex items-center justify-center font-bold text-xs">
                    {readiness}%
                  </div>
                </div>
                <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-emerald-500 h-full transition-all duration-500" style={{ width: `${readiness}%` }} />
                </div>
              </Card>

              {/* Matched Skills Count */}
              <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col justify-between shadow-xs">
                <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                  <span className="text-xs font-bold text-emerald-700 uppercase tracking-wider">Verified Skills</span>
                  <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                </div>
                <div className="py-4">
                  <span className="text-3xl font-black text-gray-900">{matched.length} Skills</span>
                  <span className="text-xs text-gray-500 block mt-1">Detected & verified on your resume</span>
                </div>
                <div className="text-[11px] text-emerald-700 font-semibold bg-emerald-50 px-2 py-1 rounded">
                  ✓ Aligned with industry standards
                </div>
              </Card>

              {/* Skill Gaps Count */}
              <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col justify-between shadow-xs">
                <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                  <span className="text-xs font-bold text-rose-700 uppercase tracking-wider">Identified Skill Gaps</span>
                  <AlertTriangle className="w-5 h-5 text-rose-600" />
                </div>
                <div className="py-4">
                  <span className="text-3xl font-black text-gray-900">{missing.length} Gaps</span>
                  <span className="text-xs text-gray-500 block mt-1">Recommended for sprint focus</span>
                </div>
                <div className="text-[11px] text-rose-700 font-semibold bg-rose-50 px-2 py-1 rounded">
                  ⚡ Learning paths available below
                </div>
              </Card>
            </div>

            {/* Detailed Skills Comparison Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Matched Skills */}
              <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col gap-4 shadow-xs">
                <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                  <h3 className="font-bold text-gray-900 text-base flex items-center gap-2">
                    <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                    <span>Verified Skills on Resume ({matched.length})</span>
                  </h3>
                  <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-xs font-bold">
                    Matched
                  </span>
                </div>

                <div className="flex flex-wrap gap-2">
                  {matched.length === 0 ? (
                    <span className="text-xs text-gray-400 italic">No skills matched directly.</span>
                  ) : (
                    matched.map((s, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1.5 bg-emerald-50 text-emerald-900 rounded-xl font-bold text-xs border border-emerald-200 flex items-center gap-1.5 shadow-2xs"
                      >
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                        <span>{s}</span>
                      </span>
                    ))
                  )}
                </div>
              </Card>

              {/* Critical Missing Skills */}
              <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col gap-4 shadow-xs">
                <div className="flex items-center justify-between border-b border-gray-100 pb-3">
                  <h3 className="font-bold text-gray-900 text-base flex items-center gap-2">
                    <AlertTriangle className="w-5 h-5 text-rose-600" />
                    <span>Critical Skill Gaps ({missing.length})</span>
                  </h3>
                  <span className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 text-xs font-bold">
                    Target Area
                  </span>
                </div>

                <div className="flex flex-wrap gap-2">
                  {missing.length === 0 ? (
                    <span className="text-xs text-emerald-600 font-semibold">No critical gaps! You match all requirements.</span>
                  ) : (
                    missing.map((s, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1.5 bg-rose-50 text-rose-900 rounded-xl font-bold text-xs border border-rose-200 flex items-center gap-1.5 shadow-2xs"
                      >
                        <AlertTriangle className="w-3.5 h-3.5 text-rose-600 shrink-0" />
                        <span>{s}</span>
                      </span>
                    ))
                  )}
                </div>
              </Card>
            </div>

            {/* Step-by-Step AI Learning Roadmap */}
            {roadmap.length > 0 && (
              <Card hover={false} className="bg-white border border-gray-200 p-6 rounded-2xl flex flex-col gap-5 shadow-xs">
                <div className="flex items-center justify-between border-b border-gray-100 pb-4">
                  <div>
                    <h3 className="text-lg font-extrabold text-gray-900 flex items-center gap-2">
                      <BookOpen className="w-5 h-5 text-royal-blue" />
                      <span>Recommended Step-by-Step Learning Roadmap</span>
                    </h3>
                    <p className="text-xs text-gray-500 mt-0.5">
                      Prioritized learning milestones designed by Gemini AI to close your technical gaps
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {roadmap.map((item, idx) => (
                    <div
                      key={idx}
                      className="p-4 bg-gray-50/80 border border-gray-200 rounded-xl flex flex-col justify-between gap-3 hover:border-royal-blue/40 transition-fast"
                    >
                      <div className="flex items-start justify-between gap-2 border-b border-gray-200 pb-2.5">
                        <div>
                          <span className="text-[10px] font-bold text-gray-400 uppercase">Module #{idx + 1}</span>
                          <h4 className="font-extrabold text-sm text-gray-900 block">{item.skill_name}</h4>
                        </div>
                        <span className="flex items-center gap-1 text-[11px] font-bold text-indigo-700 bg-indigo-50 px-2 py-1 rounded-lg border border-indigo-100 shrink-0">
                          <Clock className="w-3 h-3 text-indigo-500" /> ~{item.estimated_learning_hours} hrs
                        </span>
                      </div>

                      <div className="flex flex-col gap-1.5 text-xs text-gray-600">
                        {item.recommended_topics?.map((t, tIdx) => (
                          <div key={tIdx} className="flex items-start gap-1.5">
                            <span className="text-royal-blue font-bold">•</span>
                            <span className="text-gray-700">{t}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        )}

        {/* Modal */}
        <ResumeSkillGapUploader
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          onAnalysisComplete={handleAnalysisComplete}
        />
      </div>
    </DashboardLayout>
  );
};
