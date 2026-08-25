import React from 'react';
import { CheckCircle2, AlertTriangle, AlertCircle, Info } from 'lucide-react';
import { clsx } from 'clsx';

export const Alert = ({ type = 'info', title, message, className = '' }) => {
  const configs = {
    success: {
      bg: 'bg-[#ECFDF5] border-[#10B981] text-[#065F46]',
      Icon: CheckCircle2,
    },
    warning: {
      bg: 'bg-[#FFFBEB] border-[#F59E0B] text-[#78350F]',
      Icon: AlertTriangle,
    },
    error: {
      bg: 'bg-[#FEF2F2] border-[#EF4444] text-[#7F1D1D]',
      Icon: AlertCircle,
    },
    info: {
      bg: 'bg-[#DBEAFE] border-[#3B82F6] text-[#0C4A6E]',
      Icon: Info,
    },
  };

  const { bg, Icon } = configs[type] || configs.info;

  return (
    <div className={clsx('p-4 rounded-md border flex items-start gap-3 mb-4', bg, className)}>
      <Icon className="w-5 h-5 shrink-0 mt-0.5" />
      <div className="text-sm">
        {title && <h4 className="font-semibold mb-1">{title}</h4>}
        <p>{message}</p>
      </div>
    </div>
  );
};
