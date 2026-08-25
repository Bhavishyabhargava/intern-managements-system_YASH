import React, { forwardRef } from 'react';
import { clsx } from 'clsx';

export const Select = forwardRef(({
  options = [],
  error = false,
  className = '',
  children,
  ...props
}, ref) => {
  return (
    <select
      ref={ref}
      className={clsx(
        'w-full bg-white border rounded-md px-4 py-3 text-base text-gray-900 transition-fast focus:outline-none focus:ring-2 focus:ring-royal-blue/10 disabled:bg-gray-100 disabled:text-gray-400 cursor-pointer',
        error ? 'border-danger focus:border-danger' : 'border-gray-200 focus:border-royal-blue hover:border-gray-300',
        className
      )}
      {...props}
    >
      {children ? children : options.map((opt) => (
        <option key={opt.value} value={opt.value}>
          {opt.label}
        </option>
      ))}
    </select>
  );
});

Select.displayName = 'Select';
