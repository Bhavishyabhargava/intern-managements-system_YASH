import React, { useState } from 'react';
import { DashboardLayout } from '../../components/layouts/DashboardLayout';
import { AIInterviewChat } from '../../components/molecules/AIInterviewChat';
import { FormField } from '../../components/molecules/FormField';
import { Select } from '../../components/atoms/Select';
import { Button } from '../../components/atoms/Button';
import { Trophy, Sparkles, BookOpen, BrainCircuit } from 'lucide-react';

export const InterviewPrepPage = () => {
  const [role, setRole] = useState('Full Stack Engineer (React & Python)');
  const [difficulty, setDifficulty] = useState('INTERMEDIATE');
  const [interviewType, setInterviewType] = useState('TECHNICAL');
  const [sessionActive, setSessionActive] = useState(false);

  return (
    <DashboardLayout activePageTitle="AI Interview Prep Assistant">
      <div className="flex flex-col gap-6">
        {/* Header Banner */}
        <div className="bg-gradient-to-r from-primary to-blue-700 text-white rounded-2xl p-6 shadow-md flex items-center justify-between flex-wrap gap-4">
          <div className="flex flex-col gap-1 max-w-xl">
            <span className="px-2.5 py-0.5 bg-white/20 text-white font-bold text-xs rounded-full w-max flex items-center gap-1">
              <Sparkles className="w-3.5 h-3.5" /> Feature #6: AI Interview Coach
            </span>
            <h1 className="text-2xl font-black">AI Mock Interview Simulator</h1>
            <p className="text-sm text-blue-100">
              Practice real-world technical and behavioral interview questions tailored to your field. Receive immediate scoring, constructive feedback, and master key concepts.
            </p>
          </div>

          <div className="p-4 bg-white/10 rounded-2xl backdrop-blur-xs border border-white/20 flex items-center gap-3">
            <BrainCircuit className="w-10 h-10 text-white" />
            <div className="text-xs">
              <span className="font-bold block text-sm">Active AI Mode</span>
              <span className="text-blue-100">Evaluates answers in real-time</span>
            </div>
          </div>
        </div>

        {/* Configuration Bar */}
        {!sessionActive ? (
          <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-xs flex flex-col gap-5">
            <h3 className="font-bold text-gray-900 text-base">Configure Your Interview Session</h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <FormField label="Target Engineering Role">
                <Select
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  options={[
                    { label: 'Full Stack Engineer (React & Python)', value: 'Full Stack Engineer (React & Python)' },
                    { label: 'Backend API Developer (FastAPI & PostgreSQL)', value: 'Backend API Developer (FastAPI & PostgreSQL)' },
                    { label: 'Frontend UI Specialist (React & TailwindCSS)', value: 'Frontend UI Specialist (React & TailwindCSS)' },
                    { label: 'Cloud & DevOps Engineer (Docker & Linux)', value: 'Cloud & DevOps Engineer (Docker & Linux)' },
                    { label: 'AI & Data Science Trainee', value: 'AI & Data Science Trainee' },
                  ]}
                />
              </FormField>

              <FormField label="Difficulty Level">
                <Select
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value)}
                  options={[
                    { label: 'Beginner (Entry Level / Concepts)', value: 'BEGINNER' },
                    { label: 'Intermediate (Practical / Coding & DB)', value: 'INTERMEDIATE' },
                    { label: 'Advanced (System Design & Scale)', value: 'ADVANCED' },
                  ]}
                />
              </FormField>

              <FormField label="Interview Focus Type">
                <Select
                  value={interviewType}
                  onChange={(e) => setInterviewType(e.target.value)}
                  options={[
                    { label: 'Technical & Architecture', value: 'TECHNICAL' },
                    { label: 'System Design & Scalability', value: 'SYSTEM_DESIGN' },
                    { label: 'Behavioral & Leadership HR', value: 'BEHAVIORAL_HR' },
                  ]}
                />
              </FormField>
            </div>

            <div className="flex items-center justify-end pt-2">
              <Button
                variant="primary"
                size="lg"
                onClick={() => setSessionActive(true)}
                className="gap-2 shadow-md shadow-primary/20"
              >
                <Trophy className="w-4 h-4" /> Start Interview Practice
              </Button>
            </div>
          </div>
        ) : (
          <AIInterviewChat
            role={role}
            difficulty={difficulty}
            type={interviewType}
            onRestart={() => setSessionActive(false)}
          />
        )}
      </div>
    </DashboardLayout>
  );
};
