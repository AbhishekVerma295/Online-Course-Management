import React from 'react';
import clsx from 'clsx';

const ProgressBar = ({ 
  progress, 
  total, 
  showPercentage = true, 
  showText = true,
  size = 'md',
  color = 'primary'
}) => {
  const percentage = total > 0 ? Math.round((progress / total) * 100) : 0;

  const sizeClasses = {
    sm: 'h-1',
    md: 'h-2',
    lg: 'h-3',
  };

  const colorClasses = {
    primary: 'bg-primary-500',
    success: 'bg-green-500',
    warning: 'bg-yellow-500',
    danger: 'bg-red-500',
  };

  return (
    <div className="w-full">
      {(showPercentage || showText) && (
        <div className="flex items-center justify-between text-sm mb-2">
          {showText && (
            <span className="text-dark-muted">
              {progress} of {total} completed
            </span>
          )}
          {showPercentage && (
            <span className={clsx(
              'font-medium',
              color === 'primary' ? 'text-primary-400' : 
              color === 'success' ? 'text-green-400' :
              color === 'warning' ? 'text-yellow-400' : 'text-red-400'
            )}>
              {percentage}%
            </span>
          )}
        </div>
      )}
      
      <div className={clsx('progress-bar', sizeClasses[size])}>
        <div
          className={clsx('h-full rounded-full transition-all duration-500 ease-out', colorClasses[color])}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};

export default ProgressBar;
