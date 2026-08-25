import React from 'react';
import { clsx } from 'clsx';

export const Badge = ({ children, variant = 'info', className = '' }) => {
  const variants = {
    admin: 'bg-royal-blue text-white',
    manager: 'bg-light-blue text-deep-royal',
    intern: 'bg-gray-100 text-gray-700 border border-gray-200',
    success: 'bg-[#ECFDF5] text-[#065F46] border border-success/30',
    warning: 'bg-[#FFFBEB] text-[#78350F] border border-warning/30',
    danger: 'bg-[#FEF2F2] text-[#7F1D1D] border border-danger/30',
    info: 'bg-light-blue text-[#0C4A6E] border border-info/30',
  };

  return (
    <span
      className={clsx(
        'inline-flex items-center px-2 py-1 rounded text-xs font-semibold uppercase tracking-wider',
        variants[variant] || variants.info,
        className
      )}
    >
      {children}
    </span>
  );
};
