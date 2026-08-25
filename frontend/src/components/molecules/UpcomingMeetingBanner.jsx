import React from 'react';
import { Video, Calendar, Clock, ExternalLink, CheckCircle2, User, Sparkles } from 'lucide-react';
import { Button } from '../atoms/Button';

export const UpcomingMeetingBanner = ({ meeting, onDismiss }) => {
  if (!meeting) return null;

  const { title, scheduled_time, meeting_link, agenda, manager_name } = meeting;

  const handleJoin = () => {
    if (meeting_link) {
      window.open(meeting_link, '_blank', 'noopener,noreferrer');
    }
  };

  return (
    <div className="bg-gradient-to-r from-emerald-600 via-teal-600 to-blue-600 text-white rounded-2xl p-5 shadow-md flex items-center justify-between flex-wrap gap-4 border border-emerald-400/30 animate-fade-in">
      <div className="flex items-start gap-3.5">
        <div className="p-3 bg-white/20 rounded-2xl backdrop-blur-xs shrink-0 text-white shadow-inner">
          <Video className="w-6 h-6 animate-pulse" />
        </div>
        <div className="flex flex-col gap-1">
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 bg-white text-emerald-800 text-[10px] font-black uppercase rounded-full tracking-wider shadow-xs">
              1-on-1 Sync Meeting Scheduled
            </span>
            {manager_name && (
              <span className="text-xs text-white/90 font-semibold flex items-center gap-1">
                <User className="w-3.5 h-3.5" /> With Manager {manager_name}
              </span>
            )}
          </div>

          <h3 className="font-bold text-white text-base leading-snug">
            {title || '1-on-1 Performance Sync & Sprint Review'}
          </h3>

          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-emerald-100 mt-0.5">
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" /> {scheduled_time || 'Upcoming'}
            </span>
            {agenda && (
              <span className="italic opacity-90 truncate max-w-md">
                • {agenda}
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="flex items-center gap-2">
        {onDismiss && (
          <button
            type="button"
            onClick={onDismiss}
            className="text-xs text-white/70 hover:text-white px-2 py-1 transition-colors"
          >
            Dismiss
          </button>
        )}
        <Button
          variant="secondary"
          size="md"
          onClick={handleJoin}
          className="bg-white text-emerald-700 hover:bg-emerald-50 border-none font-bold gap-2 shadow-lg hover:scale-105 transition-all duration-200"
        >
          <ExternalLink className="w-4 h-4" />
          Join Google Meet Now
        </Button>
      </div>
    </div>
  );
};
