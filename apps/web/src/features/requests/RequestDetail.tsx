// Slide-over panel showing the full (redacted) detail of one recorded request.
import { Badge } from "../../components/ui";
import {
  formatBytes,
  formatDuration,
  formatTimestamp,
  methodColor,
  statusColor,
} from "../../lib/format";
import type { RequestEvent } from "../../lib/types";

function KeyValueTable({ data }: { data: Record<string, string> }) {
  const entries = Object.entries(data);
  if (entries.length === 0) {
    return <p className="text-sm text-slate-400">None</p>;
  }
  return (
    <div className="overflow-hidden rounded-lg border border-slate-200">
      <table className="w-full text-left text-xs">
        <tbody>
          {entries.map(([k, v]) => (
            <tr key={k} className="border-b border-slate-100 last:border-0">
              <td className="w-1/3 bg-slate-50 px-3 py-1.5 font-mono font-medium text-slate-600">
                {k}
              </td>
              <td className="px-3 py-1.5 font-mono break-all text-slate-800">
                {v}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-xs uppercase tracking-wide text-slate-400">
        {label}
      </div>
      <div className="mt-0.5 break-all text-sm text-slate-800">{value}</div>
    </div>
  );
}

export default function RequestDetail({
  event,
  onClose,
}: {
  event: RequestEvent;
  onClose: () => void;
}) {
  return (
    <div className="fixed inset-0 z-20 flex justify-end">
      <div
        className="absolute inset-0 bg-slate-900/30"
        onClick={onClose}
        aria-hidden
      />
      <div className="scroll-thin relative h-full w-full max-w-lg overflow-y-auto bg-white shadow-2xl">
        <div className="sticky top-0 z-10 flex items-center justify-between gap-3 bg-ink px-5 py-4 text-white">
          <div className="flex min-w-0 items-center gap-2">
            <Badge className={methodColor(event.method)}>{event.method}</Badge>
            <span className="truncate font-mono text-sm">{event.path}</span>
          </div>
          <button
            onClick={onClose}
            className="shrink-0 rounded-md px-2 py-1 text-sm text-slate-300 hover:bg-white/10 hover:text-white"
          >
            Close
          </button>
        </div>

        <div className="space-y-6 p-5">
          <div className="grid grid-cols-2 gap-4">
            <div className="col-span-2">
              <Field label="Request ID" value={event.request_id} />
            </div>
            <Field label="Time" value={formatTimestamp(event.created_at)} />
            <div>
              <div className="text-xs uppercase tracking-wide text-slate-400">
                Status
              </div>
              <div className="mt-0.5">
                <Badge className={statusColor(event.response_status)}>
                  {event.response_status}
                </Badge>
              </div>
            </div>
            <Field label="Duration" value={formatDuration(event.duration_ms)} />
            <Field label="Source IP" value={event.source_ip ?? "-"} />
            <Field
              label="Payload"
              value={`${formatBytes(event.request_bytes)} in · ${formatBytes(
                event.response_bytes,
              )} out`}
            />
          </div>

          <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
            <div className="text-xs uppercase tracking-wide text-slate-400">
              Authentication
            </div>
            <div className="mt-2 flex flex-wrap items-center gap-2 text-sm">
              <Badge className="bg-slate-200 text-slate-700">
                {event.auth_type ?? "none"}
              </Badge>
              {event.auth_present !== null ? (
                <Badge
                  className={
                    event.auth_present
                      ? "bg-sky-100 text-sky-700"
                      : "bg-slate-100 text-slate-500"
                  }
                >
                  {event.auth_present ? "credentials present" : "no credentials"}
                </Badge>
              ) : null}
              {event.auth_valid !== null ? (
                <Badge
                  className={
                    event.auth_valid
                      ? "bg-emerald-100 text-emerald-700"
                      : "bg-red-100 text-red-700"
                  }
                >
                  {event.auth_valid ? "valid" : "invalid"}
                </Badge>
              ) : null}
            </div>
            {event.auth_error_code ? (
              <div className="mt-2 font-mono text-xs text-red-600">
                {event.auth_error_code}
              </div>
            ) : null}
          </div>

          <div>
            <h3 className="mb-2 text-sm font-medium text-slate-700">
              User agent
            </h3>
            <p className="break-all font-mono text-xs text-slate-700">
              {event.user_agent ?? "-"}
            </p>
          </div>

          <div>
            <h3 className="mb-2 text-sm font-medium text-slate-700">
              Query parameters
            </h3>
            <KeyValueTable data={event.query_params_redacted} />
          </div>

          <div>
            <h3 className="mb-2 text-sm font-medium text-slate-700">Headers</h3>
            <KeyValueTable data={event.headers_redacted} />
          </div>
        </div>
      </div>
    </div>
  );
}
