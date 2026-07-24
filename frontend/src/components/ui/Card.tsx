import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
}

export const Card: React.FC<CardProps> = ({ children, className = '' }) => {
  return (
    <div className={`bg-white rounded-2xl border border-slate-200/80 shadow-soft p-6 transition-all duration-300 ${className}`}>
      {children}
    </div>
  );
};
