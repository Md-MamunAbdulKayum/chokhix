// Request explorer: filter, sort, paginate recorded events, open one for detail,
// and clear history. All filtering/pagination happens server-side.
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { formatDuration, formatTimestamp, methodColor, statusColor } from "../../lib/format";
import {
  Badge,
  Card,
  EmptyState,
  ErrorState,
  PageHeader,
  Spinner,
  buttonSecondary,
  fieldClass,
} from "../../components/ui";
import type { RequestEvent, RequestFilters } from "../../lib/types";
import RequestDetail from "./RequestDetail";

const PAGE_SIZE = 25;

const emptyFilters: RequestFilters = {
  method: "",
  path: "",
  auth_type: "",
};

export default function RequestsPage() {
  const queryClient = useQueryClient();
  const [filters, setFilters] = useState<RequestFilters>(emptyFilters);
  const [authValid, setAuthValid] = useState<"" | "true" | "false">("");
  const [offset, setOffset] = useState(0);
  const [selected, setSelected] = useState<RequestEvent | null>(null);

  const queryParams: RequestFilters = {
    ...filters,
    method: filters.method || undefined,
    path: filters.path || undefined,
    auth_type: filters.auth_type || undefined,
    auth_valid: authValid === "" ? undefined : authValid === "true",
    limit: PAGE_SIZE,
    offset,
    sort: "created_at",
    order: "desc",
  };

  const requests = useQuery({
    queryKey: ["requests", queryParams],
    queryFn: () => api.listRequests(queryParams),
  });

  const clear = useMutation({
    mutationFn: api.clearRequests,
    onSuccess: () => {
      setOffset(0);
      setSelected(null);
      queryClient.invalidateQueries({ queryKey: ["requests"] });
      queryClient.invalidateQueries({ queryKey: ["stats"] });
    },
  });

  function resetAndSet(patch: Partial<RequestFilters>) {
    setOffset(0);
    setFilters((current) => ({ ...current, ...patch }));
  }

  const page = requests.data;
  const total = page?.total ?? 0;
  const items = page?.items ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Requests"
        description="Every request the server recorded, with secret values redacted."
      >
        <button
          onClick={() => {
            if (confirm("Clear all recorded request history?")) clear.mutate();
          }}
          disabled={clear.isPending}
          className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 shadow-sm transition-colors hover:border-red-200 hover:bg-red-50 hover:text-red-700 disabled:opacity-50"
        >
          {clear.isPending ? "Clearing…" : "Clear history"}
        </button>
      </PageHeader>

      <Card className="p-4">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <label className="block">
            <span className="text-xs font-medium text-slate-500">Method</span>
            <select
              value={filters.method}
              onChange={(e) => resetAndSet({ method: e.target.value })}
              className={fieldClass}
            >
              <option value="">Any</option>
              <option>GET</option>
              <option>POST</option>
              <option>PUT</option>
              <option>PATCH</option>
              <option>DELETE</option>
            </select>
          </label>
          <label className="block">
            <span className="text-xs font-medium text-slate-500">Path contains</span>
            <input
              value={filters.path}
              onChange={(e) => resetAndSet({ path: e.target.value })}
              placeholder="/api/v1/auth"
              className={fieldClass}
            />
          </label>
          <label className="block">
            <span className="text-xs font-medium text-slate-500">Auth type</span>
            <select
              value={filters.auth_type}
              onChange={(e) => resetAndSet({ auth_type: e.target.value })}
              className={fieldClass}
            >
              <option value="">Any</option>
              <option value="basic">basic</option>
              <option value="bearer">bearer</option>
              <option value="apikey">apikey</option>
              <option value="custom-header">custom-header</option>
            </select>
          </label>
          <label className="block">
            <span className="text-xs font-medium text-slate-500">Auth result</span>
            <select
              value={authValid}
              onChange={(e) => {
                setOffset(0);
                setAuthValid(e.target.value as "" | "true" | "false");
              }}
              className={fieldClass}
            >
              <option value="">Any</option>
              <option value="true">Valid</option>
              <option value="false">Invalid</option>
            </select>
          </label>
        </div>
      </Card>

      {requests.isLoading ? (
        <Spinner />
      ) : requests.isError ? (
        <ErrorState message={(requests.error as Error).message} />
      ) : items.length === 0 ? (
        <EmptyState message="No requests match these filters." />
      ) : (
        <Card>
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50/80 text-[11px] uppercase tracking-wide text-slate-400">
              <tr>
                <th className="px-5 py-2.5 font-medium">Time</th>
                <th className="px-5 py-2.5 font-medium">Method</th>
                <th className="px-5 py-2.5 font-medium">Path</th>
                <th className="px-5 py-2.5 font-medium">Status</th>
                <th className="px-5 py-2.5 font-medium">Auth</th>
                <th className="px-5 py-2.5 font-medium">Result</th>
                <th className="px-5 py-2.5 font-medium">Duration</th>
              </tr>
            </thead>
            <tbody>
              {items.map((event) => {
                const active = selected?.request_id === event.request_id;
                return (
                  <tr
                    key={event.request_id}
                    role="button"
                    tabIndex={0}
                    onClick={() => setSelected(event)}
                    onKeyDown={(keyEvent) => {
                      if (keyEvent.key === "Enter" || keyEvent.key === " ") {
                        keyEvent.preventDefault();
                        setSelected(event);
                      }
                    }}
                    className={`cursor-pointer border-t border-slate-100 transition-colors ${
                      active ? "bg-blue-50/70" : "hover:bg-slate-50"
                    }`}
                  >
                    <td className="px-5 py-2.5 whitespace-nowrap text-slate-500">
                      {formatTimestamp(event.created_at)}
                    </td>
                    <td className="px-5 py-2.5">
                      <Badge className={methodColor(event.method)}>{event.method}</Badge>
                    </td>
                    <td className="px-5 py-2.5 font-mono text-xs text-slate-700">{event.path}</td>
                    <td className="px-5 py-2.5">
                      <Badge className={statusColor(event.response_status)}>
                        {event.response_status}
                      </Badge>
                    </td>
                    <td className="px-5 py-2.5 text-slate-600">{event.auth_type ?? "none"}</td>
                    <td className="px-5 py-2.5">
                      <AuthResultBadge valid={event.auth_valid} />
                    </td>
                    <td className="px-5 py-2.5 tabular-nums text-slate-600">
                      {formatDuration(event.duration_ms)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>

          <div className="flex items-center justify-between border-t border-slate-100 px-5 py-3 text-sm text-slate-600">
            <span>
              {offset + 1}–{Math.min(offset + PAGE_SIZE, total)} of {total}
            </span>
            <div className="flex gap-2">
              <button
                onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
                disabled={offset === 0}
                className={buttonSecondary}
              >
                Previous
              </button>
              <button
                onClick={() => setOffset(offset + PAGE_SIZE)}
                disabled={offset + PAGE_SIZE >= total}
                className={buttonSecondary}
              >
                Next
              </button>
            </div>
          </div>
        </Card>
      )}

      {selected ? (
        <RequestDetail event={selected} onClose={() => setSelected(null)} />
      ) : null}
    </div>
  );
}

function AuthResultBadge({ valid }: { valid: boolean | null }) {
  if (valid === true) return <Badge className="bg-emerald-100 text-emerald-700">valid</Badge>;
  if (valid === false) return <Badge className="bg-red-100 text-red-700">invalid</Badge>;
  return <span className="text-slate-400">n/a</span>;
}
