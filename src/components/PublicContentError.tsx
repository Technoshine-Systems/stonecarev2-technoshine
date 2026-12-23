import { AlertTriangle } from "lucide-react";
import { PublicApiError } from "@/lib/public-api";

type PublicContentErrorProps = {
  error: unknown;
  retry?: () => void;
};

export function PublicContentError({ error, retry }: PublicContentErrorProps) {
  const message =
    error instanceof PublicApiError
      ? error.message
      : "An unexpected error occurred while loading published content.";

  return (
    <div
      role="alert"
      className="flex flex-col gap-3 border border-amber-500/40 bg-amber-50 px-4 py-3 text-sm text-amber-950 sm:flex-row sm:items-center sm:justify-between"
    >
      <div className="flex items-start gap-3">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" aria-hidden="true" />
        <div>
          <p className="font-semibold">Published content could not be refreshed.</p>
          <p className="mt-1 break-words">{message}</p>
        </div>
      </div>
      {retry && (
        <button
          type="button"
          onClick={retry}
          className="min-h-9 shrink-0 border border-amber-800/30 px-3 py-1 font-display text-xs font-bold uppercase tracking-wider transition hover:bg-amber-100"
        >
          Retry
        </button>
      )}
    </div>
  );
}
