import React, { forwardRef } from 'react';
import { clsx } from 'clsx';

export const Input = forwardRef(({
  type = 'text',
  placeholder = '',
  error = false,
  success = false,
  disabled = false,
  className = '',
  ...props
}, ref) => {
  return (
    <input
      ref={ref}
      type={type}
      placeholder={placeholder}
      disabled={disabled}
      className={clsx(
        'w-full bg-white border rounded-md px-4 py-3 text-base text-gray-900 placeholder-gray-400 transition-fast focus:outline-none disabled:bg-gray-100 disabled:text-gray-400',
        error
          ? 'border-danger focus:border-danger focus:ring-2 focus:ring-danger/20'
          : success
          ? 'border-success focus:border-success focus:ring-2 focus:ring-success/20'
          : 'border-gray-200 focus:border-royal-blue focus:ring-2 focus:ring-royal-blue/10 hover:border-gray-300',
        className
      )}
      {...props}
    />
  );
});

Input.displayName = 'Input';
