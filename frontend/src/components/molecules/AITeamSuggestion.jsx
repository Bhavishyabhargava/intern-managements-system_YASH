import React, { useState } from 'react';
import { Users2, Sparkles, Award, ShieldCheck, CheckCircle, ArrowRight } from 'lucide-react';
import { Modal } from './Modal';
import { Button } from '../atoms/Button';
import { FormField } from './FormField';
import { Input } from '../atoms/Input';
import { Select } from '../atoms/Select';
import { Alert } from './Alert';
import { aiService } from '../../services/aiService';

export const AITeamSuggestion = ({ isOpen, onClose, projects = [], interns = [] }) => {
  const [selectedProjectId, setSelectedProjectId] = useState('');
  const [teamSize, setTeamSize] = useState(2);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleMatch = async (e) => {
    e.preventDefault();
    if (!selectedProjectId) return;
    const project = projects.find((p) => String(p.id) === String(selectedProjectId));
    if (!project) return;

    setLoading(true);
    setError('');
    try {
      const candidates = interns.map((i) => ({
        id: i.id,
        name: i.user?.full_name || `Intern #${i.id}`,
        skills: ["React", "Python", "FastAPI", "SQL", "TailwindCSS"],
        major: i.major || "Computer Science",
        active_tasks_count: 2,
      }));

      const res = await aiService.matchTeam({
        project_name: project.name,
        project_description: project.description,
        required_technologies: ["React", "FastAPI", "PostgreSQL", "TailwindCSS"],
        team_size: parseInt(teamSize) || 2,
        candidates: candidates,
      });

      if (res.data) {
        setResult(res.data);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to generate AI team matching');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={() => {
        onClose();
        setResult(null);
      }}
      title="AI Team Collaboration Matcher"
    >
      <div className="flex flex-col gap-4">
        {error && <Alert type="error" message={error} />}

        {!result ? (
          <form onSubmit={handleMatch} className="flex flex-col gap-3">
            <FormField label="Target Project" required>
              <Select
                value={selectedProjectId}
                onChange={(e) => setSelectedProjectId(e.target.value)}
                required
              >
                <option value="">Select Project</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </Select>
            </FormField>

            <FormField label="Desired Pod Size">
              <Select
                value={teamSize}
                onChange={(e) => setTeamSize(e.target.value)}
                options={[
                  { label: 'Pair (2 Interns)', value: 2 },
                  { label: 'Trio (3 Interns)', value: 3 },
                  { label: 'Squad (4 Interns)', value: 4 },
                ]}
              />
            </FormField>

            <div className="flex items-center justify-end gap-2 mt-3">
              <Button variant="secondary" onClick={onClose} type="button">
                Cancel
              </Button>
              <Button type="submit" variant="primary" disabled={loading || !selectedProjectId} className="gap-2">
                <Sparkles className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                {loading ? 'Finding Synergy...' : 'Assemble AI Team'}
              </Button>
            </div>
          </form>
        ) : (
          <div className="flex flex-col gap-4 text-xs">
            <div className="p-3 bg-blue-50/70 border border-blue-200 rounded-xl">
              <span className="font-bold text-gray-900 text-sm block">{result.project_name}</span>
              <p className="text-gray-600 text-[11px] mt-0.5">{result.overall_assessment}</p>
            </div>

            {/* Suggested Teams */}
            <div className="flex flex-col gap-3 max-h-72 overflow-y-auto">
              {result.suggested_teams?.map((team, idx) => (
                <div key={idx} className="p-4 bg-white border border-gray-200 rounded-xl shadow-xs flex flex-col gap-3">
                  <div className="flex items-center justify-between border-b border-gray-100 pb-2">
                    <div className="flex items-center gap-2">
                      <div className="p-1 bg-primary/10 text-primary rounded-md">
                        <Users2 className="w-4 h-4" />
                      </div>
                      <span className="font-bold text-gray-900 text-sm">{team.team_name}</span>
                    </div>

                    <div className="flex items-center gap-2">
                      <span className="bg-emerald-50 text-emerald-700 font-bold px-2 py-0.5 rounded-full border border-emerald-200 text-[11px]">
                        {team.synergy_score}% Synergy
                      </span>
                    </div>
                  </div>

                  <p className="text-gray-600 text-[11px] italic">"{team.pairing_rationale}"</p>

                  {/* Members */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {team.members?.map((m, mIdx) => (
                      <div key={mIdx} className="p-2.5 bg-gray-50 rounded-lg border border-gray-100 flex flex-col gap-1">
                        <span className="font-bold text-gray-900 text-xs">{m.name}</span>
                        <span className="text-primary font-semibold text-[10px] uppercase">{m.assigned_role}</span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {m.key_strengths_for_project?.map((str, sIdx) => (
                            <span key={sIdx} className="px-1.5 py-0.5 bg-white border border-gray-200 text-gray-600 rounded text-[10px]">
                              {str}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            <div className="flex items-center justify-between pt-2 border-t border-gray-100">
              <Button variant="secondary" size="sm" onClick={() => setResult(null)}>
                ← Change Project
              </Button>
              <Button variant="primary" size="sm" onClick={onClose}>
                Done
              </Button>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
};
