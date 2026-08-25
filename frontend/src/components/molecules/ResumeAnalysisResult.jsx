import React from 'react';
import { CheckCircle2, Award, Zap, BookOpen, ArrowRight } from 'lucide-react';
import { Button } from '../atoms/Button';

export const ResumeAnalysisResult = ({ result, onApplyToForm }) => {
  if (!result) return null;

  const { personal_info, education, skills, resume_quality } = result;

  return (
    <div className="bg-gradient-to-br from-slate-50 to-blue-50/40 border border-blue-200/80 rounded-xl p-4 flex flex-col gap-4 text-xs">
      {/* Header with Quality Score */}
      <div className="flex items-center justify-between border-b border-blue-100 pb-3">
        <div className="flex items-center gap-2">
          <div className="p-1.5 bg-primary/10 text-primary rounded-lg">
            <Award className="w-4 h-4" />
          </div>
          <div>
            <h4 className="font-bold text-gray-900 text-sm">AI Resume Extraction</h4>
            <p className="text-[11px] text-gray-500">{resume_quality?.summary || 'Candidate profile extracted successfully'}</p>
          </div>
        </div>

        {resume_quality?.score && (
          <div className="flex items-center gap-1.5 bg-white border border-blue-200 px-2.5 py-1 rounded-full shadow-xs">
            <span className="text-[11px] font-semibold text-gray-600">Score:</span>
            <span className="font-bold text-primary text-sm">{resume_quality.score}/10</span>
          </div>
        )}
      </div>

      {/* Extracted Details Grid */}
      <div className="grid grid-cols-2 gap-2 text-gray-700 bg-white p-3 rounded-lg border border-gray-100">
        <div>
          <span className="text-gray-400 block text-[10px] uppercase font-semibold">Name</span>
          <span className="font-bold text-gray-900">{personal_info?.full_name || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-400 block text-[10px] uppercase font-semibold">Email</span>
          <span className="font-medium text-gray-800 truncate block">{personal_info?.email || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-400 block text-[10px] uppercase font-semibold">College</span>
          <span className="font-medium text-gray-800">{education?.college || 'N/A'}</span>
        </div>
        <div>
          <span className="text-gray-400 block text-[10px] uppercase font-semibold">Major / Degree</span>
          <span className="font-medium text-gray-800">{education?.major || education?.degree || 'N/A'}</span>
        </div>
      </div>

      {/* Skills Badges */}
      {skills?.technical_skills && skills.technical_skills.length > 0 && (
        <div>
          <span className="text-gray-500 font-semibold mb-1.5 flex items-center gap-1">
            <Zap className="w-3 h-3 text-amber-500" /> Extracted Skills
          </span>
          <div className="flex flex-wrap gap-1">
            {skills.technical_skills.map((s, idx) => (
              <span
                key={idx}
                className="px-2 py-0.5 bg-blue-100/70 text-primary font-medium rounded text-[11px]"
              >
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Auto-fill Action Button */}
      <Button
        type="button"
        variant="primary"
        onClick={() => onApplyToForm(result)}
        className="w-full gap-2 justify-center py-2 text-xs font-bold shadow-sm"
      >
        <CheckCircle2 className="w-4 h-4" />
        Auto-Fill Registration Form
      </Button>
    </div>
  );
};
