// Settings: read-only view of the server's non-secret runtime configuration,
// as exposed by GET /admin/api/v1/settings.
import type { ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { Badge, Card, ErrorState, PageHeader, Spinner } from "../../components/ui";

function Row({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-slate-100 px-5 py-3.5 last:border-0">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-right text-sm font-medium text-slate-800">{value}</span>
    </div>
  );
}

export default function SettingsPage() {
  const settings = useQuery({ queryKey: ["settings"], queryFn: api.settings });

  if (settings.isLoading) return <Spinner />;
  if (settings.isError) return <ErrorState message={(settings.error as Error).message} />;

  const s = settings.data!;
  const memory = s.persistence_backend === "memory";

  return (
    <div className="space-y-6">
      <PageHeader
        title="Settings"
        description="Read-only runtime configuration reported by the server. Secret values are never included."
      />

      {memory ? (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 px-5 py-4 text-sm text-amber-900">
          <p className="font-semibold">In-memory history</p>
          <p className="mt-1 text-amber-800">
            Recorded requests disappear when the server restarts. Set{" "}
            <code className="rounded bg-amber-100 px-1.5 py-0.5 font-mono text-xs">
              CHOKHIX_DATABASE_URL
            </code>{" "}
            to keep them in SQLite or PostgreSQL.
          </p>
        </div>
      ) : null}

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <div className="border-b border-slate-100 px-5 py-3.5 text-sm font-semibold text-slate-800">
            Runtime
          </div>
          <Row label="Application" value={s.app_name} />
          <Row
            label="Environment"
            value={<Badge className="bg-slate-100 text-slate-700">{s.environment}</Badge>}
          />
          <Row
            label="Persistence"
            value={
              <Badge
                className={memory ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"}
              >
                {s.persistence_backend}
              </Badge>
            }
          />
          <Row label="Max recorded events" value={s.max_recorded_events.toLocaleString()} />
          <Row label="Max request body" value={`${s.max_request_body_bytes.toLocaleString()} bytes`} />
        </Card>

        <Card>
          <div className="border-b border-slate-100 px-5 py-3.5 text-sm font-semibold text-slate-800">
            Auth headers
          </div>
          <Row label="API key header" value={<code className="font-mono text-xs">{s.api_key_header}</code>} />
          <Row
            label="Custom auth header"
            value={<code className="font-mono text-xs">{s.custom_header_name}</code>}
          />
          <Row
            label="CORS origins"
            value={
              s.cors_origins.length ? (
                <span className="font-mono text-xs">{s.cors_origins.join(", ")}</span>
              ) : (
                "none"
              )
            }
          />
        </Card>
      </div>
    </div>
  );
}
