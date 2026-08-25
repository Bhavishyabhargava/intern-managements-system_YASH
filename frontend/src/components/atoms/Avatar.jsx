import React from 'react';
import { clsx } from 'clsx';

export const Avatar = ({ name = '', size = 'md', className = '' }) => {
  const getInitials = (str) => {
    if (!str) return 'U';
    const parts = str.trim().split(' ');
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return str.substring(0, 2).toUpperCase();
  };

  const sizes = {
    sm: 'w-8 h-8 text-xs',
    md: 'w-10 h-10 text-sm',
    lg: 'w-14 h-14 text-base font-bold',
  };

  return (
    <div
      className={clsx(
        'rounded-full bg-royal-blue text-white font-semibold flex items-center justify-center border-2 border-white shadow-sm shrink-0 select-none',
        sizes[size],
        className
      )}
    >
      {getInitials(name)}
    </div>
  );
};
