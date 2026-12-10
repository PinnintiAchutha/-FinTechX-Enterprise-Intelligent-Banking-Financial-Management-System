# Frontend Component & UX Guide – FinTechX

## Reusable UI Components (`frontend/src/components/`)
- `ErrorBoundary`: Resilient route error fallback with recovery reset.
- `SkeletonCard` & `SkeletonTable`: `aria-busy` animated shimmer placeholders.
- `ConfirmModal`: Accessible `role="dialog"` confirmation modal for destructive operations.
- `CreditScoreGauge`: Accessible `role="progressbar"` 300–850 AI credit gauge.
- `FXConverterWidget`: Client-side multi-currency simulator.
- `PaginationControls`, `EmptyState`, `ThemeToggleButton`, `DataTable`, `StatCard`, `StatusBadge`.

## Contexts, Hooks & Utilities
- `ToastContext` (`useToast`): Non-blocking status toast stack.
- `useDebounce`: Prevents excessive search API requests while typing.
- `formatters.ts`, `downloadCsv.ts` (with formula escaping), and `emiMath.ts`.
