// Settings: read-only view of the server's non-secret runtime configuration,
// as exposed by GET /admin/api/v1/settings.
import { useQuery } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { Badge, Card, ErrorState, Spinner } from "../../components/ui";

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-slate-100 px-5 py-3 last:border-0">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-sm font-medium text-slate-800">{value}</span>
    </div>
  );
}

export default function SettingsPage() {
  const settings = useQuery({ queryKey: ["settings"], queryFn: api.settings });

  if (settings.isLoading) return <Spinner />;
  if (settings.isError)
    return <ErrorState message={(settings.error as Error).message} />;

  const s = settings.data!;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Settings</h1>
        <p className="text-sm text-slate-500">
          Read-only runtime configuration reported by the server. Secrets are
          never exposed here.
        </p>
      </header>

      <Card>
        <Row label="Application" value={s.app_name} />
        <Row
          label="Environment"
          value={<Badge className="bg-slate-100 text-slate-700">{s.environment}</Badge>}
        />
        <Row
          label="Persistence backend"
          value={
            <Badge
              className={
                s.persistence_backend === "memory"
                  ? "bg-amber-100 text-amber-700"
                  : "bg-emerald-100 text-emerald-700"
              }
            >
              {s.persistence_backend}
            </Badge>
          }
        />
        <Row label="Max recorded events" value={s.max_recorded_events.toLocaleString()} />
        <Row
          label="Max request body"
          value={`${s.max_request_body_bytes.toLocaleString()} bytes`}
        />
        <Row label="API key header" value={<code className="font-mono">{s.api_key_header}</code>} />
        <Row
          label="Custom auth header"
          value={<code className="font-mono">{s.custom_header_name}</code>}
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

      {s.persistence_backend === "memory" ? (
        <p className="text-sm text-amber-600">
          Running with in-memory storage: recorded requests are lost on restart.
          Set CHOKHIX_DATABASE_URL to persist to SQLite or PostgreSQL.
        </p>
      ) : null}
    </div>
  );
}
