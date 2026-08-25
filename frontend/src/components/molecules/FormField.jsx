import React from 'react';

export const FormField = ({ label, required = false, error, helperText, children, className = '' }) => {
  return (
    <div className={`flex flex-col gap-2 ${className}`}>
      {label && (
        <label className="text-sm font-semibold text-gray-700">
          {label} {required && <span className="text-danger">*</span>}
        </label>
      )}
      {children}
      {error && (
        <span className="text-xs text-danger font-medium flex items-center gap-1 mt-1">
          ⚠️ {error}
        </span>
      )}
      {!error && helperText && (
        <span className="text-xs text-gray-400 mt-1">{helperText}</span>
      )}
    </div>
  );
};
