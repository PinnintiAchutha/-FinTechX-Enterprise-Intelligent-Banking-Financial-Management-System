import React from "react";

interface EmptyStateProps {
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title,
  description,
  actionLabel,
  onAction,
}) => (
  <div className="fx-card flex flex-col items-center justify-center py-10 text-center">
    <h3 className="text-base font-semibold">{title}</h3>
    <p className="mt-1 max-w-md text-xs text-slate-500 dark:text-slate-400">{description}</p>
    {actionLabel && onAction && (
      <button type="button" onClick={onAction} className="fx-btn-primary mt-4 text-xs">
        {actionLabel}
      </button>
    )}
  </div>
);
