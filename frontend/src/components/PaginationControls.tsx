import React from "react";

interface PaginationControlsProps {
  page: number;
  totalPages: number;
  totalCount: number;
  onPageChange: (nextPage: number) => void;
}

export const PaginationControls: React.FC<PaginationControlsProps> = ({
  page,
  totalPages,
  totalCount,
  onPageChange,
}) => (
  <nav aria-label="Pagination" className="flex items-center justify-between text-xs text-slate-500">
    <span>
      Page {page} of {totalPages} ({totalCount} records)
    </span>
    <div className="flex gap-2">
      <button
        type="button"
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
        className="fx-btn-secondary px-2.5 py-1"
      >
        Previous
      </button>
      <button
        type="button"
        disabled={page >= totalPages}
        onClick={() => onPageChange(page + 1)}
        className="fx-btn-secondary px-2.5 py-1"
      >
        Next
      </button>
    </div>
  </nav>
);
