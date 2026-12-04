// Overview: top-line auth metrics plus a scheme breakdown of client traffic.
// Dashboard calls to /admin and /health are left out of the chart and the
// recent list so the page describes the API under test, not itself.
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { api } from "../../lib/api";
import { formatDuration, methodColor, statusColor } from "../../lib/format";
import { Badge, Card, ErrorState, PageHeader, Spinner } from "../../components/ui";
import type { RequestEvent } from "../../lib/types";

const SCHEME_ORDER = [
  "basic",
  "bearer",
  "apikey",
  "custom-header",
  "public",
  "inspect",
] as const;

const SCHEME_LABEL: Record<string, string> = {
  basic: "Basic",
  bearer: "Bearer",
  apikey: "API key",
  "custom-header": "Custom",
  public: "Public",
  inspect: "Inspect",
};

function StatCard({
  label,
  value,
  hint,
  accent,
}: {
  label: string;
  value: string;
  hint?: string;
  accent: string;
}) {
  return (
    <Card className="relative overflow-hidden p-5">
      <span className={`absolute inset-y-0 left-0 w-1 ${accent}`} />
      <div className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-2 text-3xl font-semibold tabular-nums tracking-tight text-slate-900">
        {value}
      </div>
      {hint ? <div className="mt-1 text-xs text-slate-400">{hint}</div> : null}
    </Card>
  );
}

function clientScheme(event: RequestEvent): string | null {
  if (!event.path.startsWith("/api/")) return null;
  if (event.auth_type) return event.auth_type;
  if (event.path.includes("/public")) return "public";
  if (event.path.includes("/inspect")) return "inspect";
  return null;
}

function schemeBuckets(events: RequestEvent[]) {
  const counts = new Map<string, { valid: number; invalid: number; open: number }>();
  for (const event of events) {
    const key = clientScheme(event);
    if (!key) continue;
    const row = counts.get(key) ?? { valid: 0, invalid: 0, open: 0 };
    if (event.auth_valid === true) row.valid += 1;
    else if (event.auth_valid === false) row.invalid += 1;
    else row.open += 1;
    counts.set(key, row);
  }
  return SCHEME_ORDER.filter((key) => counts.has(key)).map((key) => ({
    scheme: SCHEME_LABEL[key] ?? key,
    ...counts.get(key)!,
  }));
}

export default function OverviewPage() {
  const stats = useQuery({ queryKey: ["stats"], queryFn: api.stats });
  const settings = useQuery({ queryKey: ["settings"], queryFn: api.settings });
  const recent = useQuery({
    queryKey: ["requests", "recent"],
    queryFn: () => api.listRequests({ limit: 200, sort: "created_at", order: "desc" }),
  });

  if (stats.isLoading || recent.isLoading) return <Spinner />;
  if (stats.isError) return <ErrorState message={(stats.error as Error).message} />;
  if (recent.isError) return <ErrorState message={(recent.error as Error).message} />;

  const s = stats.data!;
  const events = recent.data!.items;
  const clientEvents = events.filter((event) => clientScheme(event));
  const buckets = schemeBuckets(events);
  const successRate = `${s.auth_success_rate.toFixed(1)}%`;
  const backend = settings.data?.persistence_backend;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Overview"
        description="Live authentication metrics for this server. Charts count client traffic only."
      >
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
            Server live
          </span>
          {backend ? (
            <Badge
              className={
                backend === "memory"
                  ? "bg-amber-100 text-amber-800"
                  : "bg-emerald-100 text-emerald-800"
              }
            >
              {backend} store
            </Badge>
          ) : null}
        </div>
      </PageHeader>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Total requests" value={String(s.total_requests)} accent="bg-slate-400" />
        <StatCard label="Successful auth" value={String(s.successful_auth)} accent="bg-emerald-500" />
        <StatCard label="Failed auth" value={String(s.failed_auth)} accent="bg-amber-500" />
        <StatCard
          label="Auth success rate"
          value={successRate}
          hint="Attempts that included credentials"
          accent="bg-blue-600"
        />
      </div>

      <Card className="p-5">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="text-sm font-semibold text-slate-800">Client requests by scheme</h2>
          <p className="text-xs text-slate-400">Among the latest {events.length} events</p>
        </div>
        {buckets.length === 0 ? (
          <p className="py-12 text-center text-sm text-slate-400">
            No client requests yet. Send one from the playground or with curl.
          </p>
        ) : (
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={buckets} barCategoryGap="28%">
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="scheme" tick={{ fontSize: 12, fill: "#64748b" }} axisLine={false} tickLine={false} />
                <YAxis
                  allowDecimals={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  axisLine={false}
                  tickLine={false}
                  width={28}
                />
                <Tooltip
                  cursor={{ fill: "#f1f5f9" }}
                  contentStyle={{
                    borderRadius: 12,
                    borderColor: "#e2e8f0",
                    fontSize: 12,
                  }}
                />
                <Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="valid" name="Valid" stackId="auth" fill="#059669" />
                <Bar dataKey="invalid" name="Invalid" stackId="auth" fill="#d97706" />
                <Bar dataKey="open" name="No credentials" stackId="auth" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </Card>

      <Card>
        <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3.5">
          <h2 className="text-sm font-semibold text-slate-800">Recent client requests</h2>
          <Link to="/requests" className="text-sm font-medium text-blue-700 hover:text-blue-900">
            View all
          </Link>
        </div>
        {clientEvents.length === 0 ? (
          <p className="px-5 py-10 text-center text-sm text-slate-400">
            Send a request to one of the auth endpoints to see it here.
          </p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50/80 text-[11px] uppercase tracking-wide text-slate-400">
              <tr>
                <th className="px-5 py-2.5 font-medium">Method</th>
                <th className="px-5 py-2.5 font-medium">Path</th>
                <th className="px-5 py-2.5 font-medium">Status</th>
                <th className="px-5 py-2.5 font-medium">Auth</th>
                <th className="px-5 py-2.5 font-medium">Duration</th>
              </tr>
            </thead>
            <tbody>
              {clientEvents.slice(0, 8).map((event) => (
                <tr key={event.request_id} className="border-t border-slate-100">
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
                  <td className="px-5 py-2.5 tabular-nums text-slate-600">
                    {formatDuration(event.duration_ms)}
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
