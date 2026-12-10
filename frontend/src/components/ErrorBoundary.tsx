import React from "react";

interface ErrorBoundaryState {
  hasError: boolean;
  errorMessage: string;
}

export class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  ErrorBoundaryState
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, errorMessage: "" };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, errorMessage: error.message || "Unexpected UI error" };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div role="alert" className="fx-card m-6 border-rose-500/40 bg-rose-500/10 p-6">
          <h2 className="text-lg font-bold text-rose-500">Something went wrong</h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
            {this.state.errorMessage}
          </p>
          <button
            type="button"
            onClick={() => this.setState({ hasError: false, errorMessage: "" })}
            className="fx-btn-primary mt-4 text-xs"
          >
            Try Again
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
