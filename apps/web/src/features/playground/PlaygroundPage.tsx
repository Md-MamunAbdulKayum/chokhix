// Playground: fire test requests at the auth endpoints straight from the UI and
// see the normalized response. Useful for exercising the server without a
// separate HTTP client. Each call is also recorded and shows up under Requests.
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { Badge, Card, Spinner } from "../../components/ui";
import type { AuthResponse } from "../../lib/types";

type Kind = "basic" | "bearer" | "apikey" | "custom-header";

const KINDS: { id: Kind; label: string }[] = [
  { id: "basic", label: "Basic" },
  { id: "bearer", label: "Bearer" },
  { id: "apikey", label: "API key" },
  { id: "custom-header", label: "Custom header" },
];

export default function PlaygroundPage() {
  const queryClient = useQueryClient();
  const settings = useQuery({ queryKey: ["settings"], queryFn: api.settings });

  const [kind, setKind] = useState<Kind>("basic");
  const [username, setUsername] = useState("demo");
  const [password, setPassword] = useState("demo-password");
  const [token, setToken] = useState("demo-bearer-token");
  const [apiKey, setApiKey] = useState("demo-api-key");
  const [customValue, setCustomValue] = useState("demo-custom-value");
  const [result, setResult] = useState<{ status: number; body: AuthResponse } | null>(
    null,
  );

  const apiKeyHeader = settings.data?.api_key_header ?? "X-API-Key";
  const customHeader = settings.data?.custom_header_name ?? "X-Chokhix-Auth";

  // Translate the form into the request headers each provider expects.
  function buildHeaders(): Record<string, string> {
    switch (kind) {
      case "basic":
        return { Authorization: `Basic ${btoa(`${username}:${password}`)}` };
      case "bearer":
        return { Authorization: `Bearer ${token}` };
      case "apikey":
        return { [apiKeyHeader]: apiKey };
      case "custom-header":
        return { [customHeader]: customValue };
    }
  }

  const send = useMutation({
    mutationFn: () => api.testAuth(kind, buildHeaders()),
    onSuccess: (data) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ["requests"] });
      queryClient.invalidateQueries({ queryKey: ["stats"] });
    },
  });

  if (settings.isLoading) return <Spinner />;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Playground</h1>
        <p className="text-sm text-slate-500">
          Send a test request to an auth endpoint and inspect the response.
        </p>
      </header>

      <Card className="p-5">
        <div className="flex flex-wrap gap-2">
          {KINDS.map((k) => (
            <button
              key={k.id}
              onClick={() => {
                setKind(k.id);
                setResult(null);
              }}
              className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                kind === k.id
                  ? "bg-slate-900 text-white"
                  : "border border-slate-300 text-slate-700 hover:bg-slate-100"
              }`}
            >
              {k.label}
            </button>
          ))}
        </div>

        <div className="mt-5 space-y-3">
          {kind === "basic" ? (
            <div className="grid grid-cols-2 gap-3">
              <Input label="Username" value={username} onChange={setUsername} />
              <Input label="Password" value={password} onChange={setPassword} />
            </div>
          ) : null}
          {kind === "bearer" ? (
            <Input label="Bearer token" value={token} onChange={setToken} />
          ) : null}
          {kind === "apikey" ? (
            <Input
              label={`Header: ${apiKeyHeader}`}
              value={apiKey}
              onChange={setApiKey}
            />
          ) : null}
          {kind === "custom-header" ? (
            <Input
              label={`Header: ${customHeader}`}
              value={customValue}
              onChange={setCustomValue}
            />
          ) : null}
        </div>

        <div className="mt-5 flex items-center gap-3">
          <button
            onClick={() => send.mutate()}
            disabled={send.isPending}
            className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-50"
          >
            {send.isPending ? "Sending…" : `Send GET /api/v1/auth/${kind}`}
          </button>
          {send.isError ? (
            <span className="text-sm text-red-600">
              {(send.error as Error).message}
            </span>
          ) : null}
        </div>
      </Card>

      {result ? (
        <Card className="p-5">
          <div className="flex items-center gap-3">
            <h2 className="text-sm font-medium text-slate-700">Response</h2>
            <Badge
              className={
                result.body.authenticated
                  ? "bg-emerald-100 text-emerald-700"
                  : "bg-red-100 text-red-700"
              }
            >
              {result.status} · {result.body.authenticated ? "authenticated" : "rejected"}
            </Badge>
          </div>
          <pre className="scroll-thin mt-3 overflow-x-auto rounded-lg bg-slate-900 p-4 text-xs text-slate-100">
            {JSON.stringify(result.body, null, 2)}
          </pre>
        </Card>
      ) : null}
    </div>
  );
}

function Input({
  label,
  value,
  onChange,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <label className="block">
      <span className="text-xs font-medium text-slate-500">{label}</span>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-mono"
      />
    </label>
  );
}
