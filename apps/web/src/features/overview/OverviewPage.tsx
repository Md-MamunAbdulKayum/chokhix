// Overview: top-line auth metrics plus charts derived from recent requests.
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { api } from "../../lib/api";
import { formatDuration, methodColor, statusColor } from "../../lib/format";
import { Badge, Card, ErrorState, Spinner } from "../../components/ui";
import type { RequestEvent } from "../../lib/types";

function StatCard({
  label,
  value,
  hint,
}: {
  label: string;
  value: string;
  hint?: string;
}) {
  return (
    <Card className="p-5">
      <div className="text-sm text-slate-500">{label}</div>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{value}</div>
      {hint ? <div className="mt-1 text-xs text-slate-400">{hint}</div> : null}
    </Card>
  );
}

// Count recorded events by HTTP status code for the bar chart.
function statusBuckets(events: RequestEvent[]) {
  const counts = new Map<number, number>();
  for (const e of events) {
    counts.set(e.response_status, (counts.get(e.response_status) ?? 0) + 1);
  }
  return [...counts.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([status, count]) => ({ status: String(status), count, raw: status }));
}

export default function OverviewPage() {
  const stats = useQuery({ queryKey: ["stats"], queryFn: api.stats });
  const recent = useQuery({
    queryKey: ["requests", "recent"],
    queryFn: () => api.listRequests({ limit: 200, sort: "created_at", order: "desc" }),
  });

  if (stats.isLoading || recent.isLoading) return <Spinner />;
  if (stats.isError)
    return <ErrorState message={(stats.error as Error).message} />;
  if (recent.isError)
    return <ErrorState message={(recent.error as Error).message} />;

  const s = stats.data!;
  const events = recent.data!.items;
  const buckets = statusBuckets(events);
  const successRate = `${s.auth_success_rate.toFixed(1)}%`;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Overview</h1>
        <p className="text-sm text-slate-500">
          Live authentication metrics for the running server.
        </p>
      </header>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Total requests" value={String(s.total_requests)} />
        <StatCard label="Successful auth" value={String(s.successful_auth)} />
        <StatCard label="Failed auth" value={String(s.failed_auth)} />
        <StatCard
          label="Auth success rate"
          value={successRate}
          hint="Across attempts with credentials present"
        />
      </div>

      <Card className="p-5">
        <h2 className="text-sm font-medium text-slate-700">
          Status codes (last {events.length})
        </h2>
        {buckets.length === 0 ? (
          <p className="py-10 text-center text-sm text-slate-400">
            No requests recorded yet.
          </p>
        ) : (
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={buckets}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="status" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {buckets.map((b) => (
                    <Cell
                      key={b.status}
                      fill={
                        b.raw >= 500
                          ? "#dc2626"
                          : b.raw >= 400
                            ? "#d97706"
                            : b.raw >= 300
                              ? "#0284c7"
                              : "#059669"
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </Card>

      <Card>
        <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3">
          <h2 className="text-sm font-medium text-slate-700">Recent requests</h2>
          <Link
            to="/requests"
            className="text-sm font-medium text-slate-600 hover:text-slate-900"
          >
            View all →
          </Link>
        </div>
        {events.length === 0 ? (
          <p className="px-5 py-10 text-center text-sm text-slate-400">
            Send a request to one of the auth endpoints to see it here.
          </p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase tracking-wide text-slate-400">
              <tr>
                <th className="px-5 py-2 font-medium">Method</th>
                <th className="px-5 py-2 font-medium">Path</th>
                <th className="px-5 py-2 font-medium">Status</th>
                <th className="px-5 py-2 font-medium">Auth</th>
                <th className="px-5 py-2 font-medium">Duration</th>
              </tr>
            </thead>
            <tbody>
              {events.slice(0, 8).map((e) => (
                <tr key={e.request_id} className="border-t border-slate-100">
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
                  </td>
                  <td className="px-5 py-2 tabular-nums text-slate-600">
                    {formatDuration(e.duration_ms)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
