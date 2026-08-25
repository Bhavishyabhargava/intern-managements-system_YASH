import React from 'react';
import { clsx } from 'clsx';

export const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  disabled = false,
  className = '',
  onClick,
  type = 'button',
  ...props
}) => {
  const baseStyles = 'inline-flex items-center justify-center font-semibold rounded-md transition-fast focus:outline-none cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed';
  
  const variants = {
    primary: 'bg-royal-blue text-white hover:bg-deep-royal active:bg-[#0F2460] focus:ring-2 focus:ring-royal-blue focus:ring-offset-2',
    secondary: 'bg-transparent text-royal-blue border border-gray-200 hover:bg-light-blue active:bg-light-blue focus:ring-2 focus:ring-royal-blue',
    tertiary: 'bg-transparent text-royal-blue hover:bg-light-blue hover:underline focus:underline',
    danger: 'bg-danger text-white hover:bg-[#DC2626] active:bg-[#B91C1C] focus:ring-2 focus:ring-danger focus:ring-offset-2',
  };

  const sizes = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-6 py-3 text-sm',
    lg: 'px-8 py-4 text-base',
  };

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={clsx(
        baseStyles,
        variants[variant],
        sizes[size],
        fullWidth && 'w-full',
        className
      )}
      {...props}
    >
      {children}
    </button>
  );
};
