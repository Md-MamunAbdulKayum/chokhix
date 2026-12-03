// Small presentation helpers shared across pages (dates, durations, colors).

export function formatTimestamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export function formatDuration(ms: number): string {
  if (ms < 1) return `${ms.toFixed(2)} ms`;
  if (ms < 1000) return `${ms.toFixed(1)} ms`;
  return `${(ms / 1000).toFixed(2)} s`;
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

// Tailwind classes for a status-code badge, grouped by class of status.
export function statusColor(status: number): string {
  if (status >= 500) return "bg-red-100 text-red-700";
  if (status >= 400) return "bg-amber-100 text-amber-700";
  if (status >= 300) return "bg-sky-100 text-sky-700";
  if (status >= 200) return "bg-emerald-100 text-emerald-700";
  return "bg-slate-100 text-slate-700";
}

export function methodColor(method: string): string {
  switch (method.toUpperCase()) {
    case "GET":
      return "bg-emerald-100 text-emerald-700";
    case "POST":
      return "bg-sky-100 text-sky-700";
    case "PUT":
    case "PATCH":
      return "bg-amber-100 text-amber-700";
    case "DELETE":
      return "bg-red-100 text-red-700";
    default:
      return "bg-slate-100 text-slate-700";
  }
}
