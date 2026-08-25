import React, { useState } from 'react';
import { Send, Sparkles, Award, CheckCircle, AlertCircle, HelpCircle, Trophy, RefreshCw } from 'lucide-react';
import { Button } from '../atoms/Button';
import { aiService } from '../../services/aiService';

export const AIInterviewChat = ({ role, difficulty, type, onRestart }) => {
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [userAnswer, setUserAnswer] = useState('');
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showHint, setShowHint] = useState(false);
  const [finalScorecard, setFinalScorecard] = useState(null);
  const [started, setStarted] = useState(false);

  const startSession = async () => {
    setLoading(true);
    try {
      const res = await aiService.startInterview({
        target_role: role,
        difficulty_level: difficulty,
        interview_type: type,
      });
      if (res.data) {
        setCurrentQuestion(res.data);
        setStarted(true);
      }
    } catch (err) {
      console.error('Failed to start interview', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSubmit = async (e) => {
    e.preventDefault();
    if (!userAnswer.trim() || !currentQuestion) return;

    setLoading(true);
    try {
      const res = await aiService.submitInterviewAnswer({
        target_role: role,
        difficulty_level: difficulty,
        question_number: currentQuestion.question_number,
        total_questions: currentQuestion.total_questions,
        question_text: currentQuestion.question_text,
        user_answer: userAnswer,
      });

      if (res.data) {
        const evalData = res.data;
        setHistory((prev) => [
          ...prev,
          {
            question: currentQuestion,
            answer: userAnswer,
            evaluation: evalData,
          },
        ]);

        setUserAnswer('');
        setShowHint(false);

        if (evalData.is_concluded) {
          setFinalScorecard(evalData.final_scorecard || 'Interview session completed successfully!');
          setCurrentQuestion(null);
        } else if (evalData.next_question) {
          setCurrentQuestion(evalData.next_question);
        }
      }
    } catch (err) {
      console.error('Failed to evaluate answer', err);
    } finally {
      setLoading(false);
    }
  };

  if (!started) {
    return (
      <div className="bg-white border border-gray-100 rounded-2xl p-8 shadow-sm flex flex-col items-center justify-center text-center gap-5 min-h-[350px]">
        <div className="p-4 bg-primary/10 text-primary rounded-2xl">
          <Trophy className="w-8 h-8" />
        </div>
        <div>
          <h3 className="text-xl font-bold text-gray-900">Ready for your {role} Mock Interview?</h3>
          <p className="text-sm text-gray-500 max-w-md mt-1">
            Experience realistic technical questions, receive instant AI scoring, and master ideal answers before your real company interview.
          </p>
        </div>
        <Button variant="primary" size="lg" onClick={startSession} disabled={loading} className="gap-2 shadow-lg shadow-primary/20">
          <Sparkles className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          {loading ? 'Initializing AI Interviewer...' : 'Start 5-Question Mock Interview'}
        </Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6 max-w-4xl mx-auto">
      {/* Session Progress Header */}
      <div className="flex items-center justify-between bg-white p-4 rounded-xl border border-gray-200 shadow-xs">
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-1 bg-primary text-white text-xs font-bold rounded-lg">
            {type}
          </span>
          <span className="text-sm font-bold text-gray-800">{role} ({difficulty})</span>
        </div>

        {currentQuestion && (
          <span className="text-xs font-bold text-gray-500 bg-gray-100 px-3 py-1 rounded-full">
            Question {currentQuestion.question_number} of {currentQuestion.total_questions}
          </span>
        )}

        <Button variant="secondary" size="sm" onClick={onRestart} className="gap-1.5 text-xs">
          <RefreshCw className="w-3.5 h-3.5" /> Restart
        </Button>
      </div>

      {/* Answer History & Realtime Evaluations */}
      {history.map((item, idx) => (
        <div key={idx} className="flex flex-col gap-3 bg-white border border-gray-200 p-5 rounded-2xl shadow-xs">
          {/* Question */}
          <div className="flex items-start gap-2.5">
            <span className="p-1.5 bg-blue-100 text-primary font-bold text-xs rounded-md shrink-0">
              Q{item.question.question_number}
            </span>
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-primary block">{item.question.topic_focus}</span>
              <p className="font-semibold text-gray-900 text-sm">{item.question.question_text}</p>
            </div>
          </div>

          {/* User Answer */}
          <div className="bg-gray-50 p-3.5 rounded-xl border border-gray-100 text-xs text-gray-800 ml-8">
            <span className="text-[10px] font-bold uppercase text-gray-400 block mb-1">Your Answer:</span>
            {item.answer}
          </div>

          {/* AI Evaluation */}
          <div className="bg-gradient-to-br from-slate-50 to-blue-50/50 p-4 rounded-xl border border-blue-100 ml-8 flex flex-col gap-3 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-bold text-primary flex items-center gap-1.5 text-sm">
                <Award className="w-4 h-4" /> AI Evaluation
              </span>
              <span className="px-2.5 py-0.5 bg-white border border-blue-200 font-black text-primary rounded-full text-xs shadow-xs">
                Score: {item.evaluation.score_out_of_10}/10
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              <div className="bg-white p-2.5 rounded-lg border border-gray-100">
                <span className="text-emerald-700 font-bold block mb-1 flex items-center gap-1">
                  <CheckCircle className="w-3.5 h-3.5" /> Strengths:
                </span>
                <ul className="text-gray-600 flex flex-col gap-0.5">
                  {item.evaluation.strengths?.map((s, sI) => (
                    <li key={sI}>• {s}</li>
                  ))}
                </ul>
              </div>

              <div className="bg-white p-2.5 rounded-lg border border-gray-100">
                <span className="text-amber-700 font-bold block mb-1 flex items-center gap-1">
                  <AlertCircle className="w-3.5 h-3.5" /> How to Improve:
                </span>
                <ul className="text-gray-600 flex flex-col gap-0.5">
                  {item.evaluation.areas_to_improve?.map((a, aI) => (
                    <li key={aI}>• {a}</li>
                  ))}
                </ul>
              </div>
            </div>

            <p className="text-[11px] text-gray-600 italic bg-white/70 p-2.5 rounded-lg border border-blue-50">
              💡 <strong>Key Concept:</strong> {item.evaluation.ideal_answer_concept}
            </p>
          </div>
        </div>
      ))}

      {/* Active Question Input or Final Scorecard */}
      {currentQuestion && (
        <div className="bg-white border-2 border-primary/20 rounded-2xl p-6 shadow-sm flex flex-col gap-4">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-start gap-2.5">
              <span className="p-2 bg-primary text-white font-black text-sm rounded-xl shrink-0">
                Q{currentQuestion.question_number}
              </span>
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-primary block">
                  Topic: {currentQuestion.topic_focus}
                </span>
                <h4 className="font-bold text-gray-900 text-base mt-0.5">
                  {currentQuestion.question_text}
                </h4>
              </div>
            </div>

            {currentQuestion.hints && currentQuestion.hints.length > 0 && (
              <button
                type="button"
                onClick={() => setShowHint(!showHint)}
                className="text-xs font-semibold text-primary hover:text-primary-dark flex items-center gap-1 shrink-0 p-1.5 bg-blue-50 rounded-lg"
              >
                <HelpCircle className="w-3.5 h-3.5" /> {showHint ? 'Hide Hint' : 'Need Hint?'}
              </button>
            )}
          </div>

          {showHint && currentQuestion.hints && (
            <div className="p-3 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-900">
              💡 <strong>Interview Hint:</strong> {currentQuestion.hints.join(' • ')}
            </div>
          )}

          <form onSubmit={handleAnswerSubmit} className="flex flex-col gap-3">
            <textarea
              value={userAnswer}
              onChange={(e) => setUserAnswer(e.target.value)}
              placeholder="Type your detailed answer here as you would explain to an interviewer..."
              rows={4}
              required
              className="w-full p-4 text-sm border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary/20 focus:border-primary focus:outline-none resize-none"
            />

            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">
                {userAnswer.split(/\s+/).filter(Boolean).length} words
              </span>
              <Button type="submit" variant="primary" disabled={loading || !userAnswer.trim()} className="gap-2 shadow-md shadow-primary/20">
                <Send className="w-4 h-4" />
                {loading ? 'AI Evaluating Answer...' : 'Submit Answer'}
              </Button>
            </div>
          </form>
        </div>
      )}

      {/* Final Scorecard Banner */}
      {finalScorecard && (
        <div className="bg-gradient-to-br from-emerald-50 to-blue-50 border-2 border-emerald-200 p-8 rounded-2xl text-center flex flex-col items-center gap-4 shadow-sm">
          <div className="p-4 bg-emerald-500 text-white rounded-2xl shadow-md">
            <Trophy className="w-8 h-8" />
          </div>
          <div>
            <h3 className="text-2xl font-black text-gray-900">Mock Interview Complete! 🎉</h3>
            <p className="text-sm text-gray-600 max-w-lg mt-1">{finalScorecard}</p>
          </div>
          <Button variant="primary" size="lg" onClick={onRestart} className="mt-2">
            Practice Another Interview
          </Button>
        </div>
      )}
    </div>
  );
};
