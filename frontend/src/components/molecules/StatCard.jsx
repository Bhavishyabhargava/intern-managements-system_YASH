import React from 'react';
import { Card } from './Card';

export const StatCard = ({ title, value, subtext, icon: Icon, color = 'royal-blue' }) => {
  const valStr = String(value ?? 0);
  const isLongText = valStr.length > 5;

  return (
    <Card className="flex items-center justify-between">
      <div className="flex flex-col gap-1 min-w-0 pr-2">
        <span className="text-sm font-semibold text-gray-600 truncate">{title}</span>
        <span
          className={`font-bold text-gray-900 tracking-tight truncate ${
            isLongText ? 'text-lg py-1' : 'text-3xl'
          }`}
          title={valStr}
        >
          {value ?? 0}
        </span>
        {subtext && <span className="text-xs text-gray-400 mt-1 truncate">{subtext}</span>}
      </div>
      {Icon && (
        <div className="w-12 h-12 rounded-lg bg-light-blue text-royal-blue flex items-center justify-center shrink-0">
          <Icon className="w-6 h-6" />
        </div>
      )}
    </Card>
  );
};
