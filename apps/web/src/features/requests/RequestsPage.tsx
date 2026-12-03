// Request explorer: filter, sort, paginate recorded events, open one for detail,
// and clear history. All filtering/pagination happens server-side.
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { formatDuration, formatTimestamp, methodColor, statusColor } from "../../lib/format";
import { Badge, Card, EmptyState, ErrorState, Spinner } from "../../components/ui";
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
      queryClient.invalidateQueries({ queryKey: ["requests"] });
      queryClient.invalidateQueries({ queryKey: ["stats"] });
    },
  });

  function resetAndSet(patch: Partial<RequestFilters>) {
    setOffset(0);
    setFilters((f) => ({ ...f, ...patch }));
  }

  const page = requests.data;
  const total = page?.total ?? 0;
  const items = page?.items ?? [];

  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Requests</h1>
          <p className="text-sm text-slate-500">
            Every request recorded by the server (values redacted).
          </p>
        </div>
        <button
          onClick={() => {
            if (confirm("Clear all recorded request history?")) clear.mutate();
          }}
          disabled={clear.isPending}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100 disabled:opacity-50"
        >
          {clear.isPending ? "Clearing…" : "Clear history"}
        </button>
      </header>

      <Card className="p-4">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <div>
            <label className="text-xs font-medium text-slate-500">Method</label>
            <select
              value={filters.method}
              onChange={(e) => resetAndSet({ method: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"
            >
              <option value="">Any</option>
              <option>GET</option>
              <option>POST</option>
              <option>PUT</option>
              <option>PATCH</option>
              <option>DELETE</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-500">Path contains</label>
            <input
              value={filters.path}
              onChange={(e) => resetAndSet({ path: e.target.value })}
              placeholder="/api/v1/auth"
              className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-500">Auth type</label>
            <select
              value={filters.auth_type}
              onChange={(e) => resetAndSet({ auth_type: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"
            >
              <option value="">Any</option>
              <option value="basic">basic</option>
              <option value="bearer">bearer</option>
              <option value="apikey">apikey</option>
              <option value="custom-header">custom-header</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-500">Auth result</label>
            <select
              value={authValid}
              onChange={(e) => {
                setOffset(0);
                setAuthValid(e.target.value as "" | "true" | "false");
              }}
              className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"
            >
              <option value="">Any</option>
              <option value="true">Valid</option>
              <option value="false">Invalid</option>
            </select>
          </div>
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
            <thead className="text-xs uppercase tracking-wide text-slate-400">
              <tr>
                <th className="px-5 py-2 font-medium">Time</th>
                <th className="px-5 py-2 font-medium">Method</th>
                <th className="px-5 py-2 font-medium">Path</th>
                <th className="px-5 py-2 font-medium">Status</th>
                <th className="px-5 py-2 font-medium">Auth</th>
                <th className="px-5 py-2 font-medium">Duration</th>
              </tr>
            </thead>
            <tbody>
              {items.map((e) => (
                <tr
                  key={e.request_id}
                  onClick={() => setSelected(e)}
                  className="cursor-pointer border-t border-slate-100 hover:bg-slate-50"
                >
                  <td className="px-5 py-2 whitespace-nowrap text-slate-500">
                    {formatTimestamp(e.created_at)}
                  </td>
                  <td className="px-5 py-2">
                    <Badge className={methodColor(e.method)}>{e.method}</Badge>
                  </td>
                  <td className="px-5 py-2 font-mono text-xs">{e.path}</td>
                  <td className="px-5 py-2">
                    <Badge className={statusColor(e.response_status)}>
                      {e.response_status}
                    </Badge>
                  </td>
                  <td className="px-5 py-2 text-slate-600">
                    {e.auth_type ?? "-"}
                    {e.auth_valid === false ? (
                      <span className="ml-1 text-red-500">✕</span>
                    ) : e.auth_valid === true ? (
                      <span className="ml-1 text-emerald-500">✓</span>
                    ) : null}
                  </td>
                  <td className="px-5 py-2 tabular-nums text-slate-600">
                    {formatDuration(e.duration_ms)}
                  </td>
                </tr>
              ))}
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
                className="rounded-lg border border-slate-300 px-3 py-1 disabled:opacity-40"
              >
                Previous
              </button>
              <button
                onClick={() => setOffset(offset + PAGE_SIZE)}
                disabled={offset + PAGE_SIZE >= total}
                className="rounded-lg border border-slate-300 px-3 py-1 disabled:opacity-40"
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
