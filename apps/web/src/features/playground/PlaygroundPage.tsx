// Playground: fire test requests at the auth endpoints straight from the UI and
// see the normalized response. Useful for exercising the server without a
// separate HTTP client. Each call is also recorded and shows up under Requests.
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "../../lib/api";
import { Badge, Card, PageHeader, Spinner, buttonPrimary, buttonSecondary, fieldClass } from "../../components/ui";
import type { AuthResponse } from "../../lib/types";

type Kind = "basic" | "bearer" | "apikey" | "custom-header";

const KINDS: { id: Kind; label: string; blurb: string }[] = [
  { id: "basic", label: "Basic", blurb: "Username and password" },
  { id: "bearer", label: "Bearer", blurb: "Authorization token" },
  { id: "apikey", label: "API key", blurb: "Header key" },
  { id: "custom-header", label: "Custom header", blurb: "Named header" },
];

const DEMO = {
  username: "demo",
  password: "demo-password",
  token: "demo-bearer-token",
  apiKey: "demo-api-key",
  customValue: "demo-custom-value",
};

export default function PlaygroundPage() {
  const queryClient = useQueryClient();
  const settings = useQuery({ queryKey: ["settings"], queryFn: api.settings });

  const [kind, setKind] = useState<Kind>("bearer");
  const [username, setUsername] = useState(DEMO.username);
  const [password, setPassword] = useState(DEMO.password);
  const [token, setToken] = useState(DEMO.token);
  const [apiKey, setApiKey] = useState(DEMO.apiKey);
  const [customValue, setCustomValue] = useState(DEMO.customValue);
  const [result, setResult] = useState<{ status: number; body: AuthResponse } | null>(null);

  const apiKeyHeader = settings.data?.api_key_header ?? "X-API-Key";
  const customHeader = settings.data?.custom_header_name ?? "X-Chokhix-Auth";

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

  function useDemo() {
    setUsername(DEMO.username);
    setPassword(DEMO.password);
    setToken(DEMO.token);
    setApiKey(DEMO.apiKey);
    setCustomValue(DEMO.customValue);
  }

  function useInvalid() {
    if (kind === "basic") setPassword("wrong-password");
    if (kind === "bearer") setToken("wrong-token");
    if (kind === "apikey") setApiKey("wrong-api-key");
    if (kind === "custom-header") setCustomValue("wrong-value");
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

  const headers = buildHeaders();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Playground"
        description="Send a credential to an auth endpoint and read the normalized response. The call is recorded with secrets redacted."
      />

      <div className="grid items-start gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <div className="grid grid-cols-2 gap-2">
            {KINDS.map((item) => {
              const active = kind === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    setKind(item.id);
                    setResult(null);
                  }}
                  className={`rounded-xl border px-3 py-2.5 text-left transition-colors ${
                    active
                      ? "border-blue-600 bg-blue-50 text-blue-950"
                      : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 hover:bg-slate-50"
                  }`}
                >
                  <div className="text-sm font-semibold">{item.label}</div>
                  <div className={`text-xs ${active ? "text-blue-700" : "text-slate-400"}`}>
                    {item.blurb}
                  </div>
                </button>
              );
            })}
          </div>

          <div className="mt-5 space-y-3">
            {kind === "basic" ? (
              <div className="grid grid-cols-2 gap-3">
                <Field label="Username" value={username} onChange={setUsername} />
                <Field label="Password" value={password} onChange={setPassword} />
              </div>
            ) : null}
            {kind === "bearer" ? <Field label="Bearer token" value={token} onChange={setToken} /> : null}
            {kind === "apikey" ? (
              <Field label={`Header: ${apiKeyHeader}`} value={apiKey} onChange={setApiKey} />
            ) : null}
            {kind === "custom-header" ? (
              <Field label={`Header: ${customHeader}`} value={customValue} onChange={setCustomValue} />
            ) : null}
          </div>

          <div className="mt-5">
            <div className="text-xs font-medium uppercase tracking-wide text-slate-400">Request</div>
            <pre className="scroll-thin mt-2 overflow-x-auto rounded-xl bg-ink p-4 text-xs leading-relaxed text-slate-100">
              <span className="text-sky-300">GET</span>
              {` /api/v1/auth/${kind}\n`}
              {Object.entries(headers)
                .map(([name, value]) => `${name}: ${value}`)
                .join("\n")}
            </pre>
          </div>

          <div className="mt-5 flex flex-wrap items-center gap-2">
            <button onClick={() => send.mutate()} disabled={send.isPending} className={buttonPrimary}>
              {send.isPending ? "Sending…" : "Send request"}
            </button>
            <button onClick={useDemo} className={buttonSecondary} type="button">
              Demo credential
            </button>
            <button onClick={useInvalid} className={buttonSecondary} type="button">
              Invalid credential
            </button>
            {send.isError ? (
              <span className="text-sm text-red-600">{(send.error as Error).message}</span>
            ) : null}
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-sm font-semibold text-slate-800">Response</h2>
            {result ? (
              <Badge
                className={
                  result.body.authenticated
                    ? "bg-emerald-100 text-emerald-700"
                    : "bg-red-100 text-red-700"
                }
              >
                {result.status} · {result.body.authenticated ? "authenticated" : "rejected"}
              </Badge>
            ) : null}
          </div>

          {result ? (
            <div className="mt-4 space-y-4">
              <dl className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <dt className="text-xs uppercase tracking-wide text-slate-400">Auth type</dt>
                  <dd className="mt-1 font-medium text-slate-800">{result.body.auth_type}</dd>
                </div>
                <div>
                  <dt className="text-xs uppercase tracking-wide text-slate-400">Principal</dt>
                  <dd className="mt-1 font-mono text-xs text-slate-800">
                    {result.body.principal ?? "none"}
                  </dd>
                </div>
              </dl>
              {result.body.error ? (
                <div className="rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                  <span className="font-mono text-xs">{result.body.error.code}</span>
                  <p className="mt-1">{result.body.error.message}</p>
                </div>
              ) : null}
              <pre className="scroll-thin overflow-x-auto rounded-xl bg-slate-950 p-4 text-xs leading-relaxed text-slate-100">
                {JSON.stringify(result.body, null, 2)}
              </pre>
            </div>
          ) : (
            <div className="mt-6 rounded-xl border border-dashed border-slate-200 bg-slate-50 px-4 py-10 text-center text-sm text-slate-500">
              Send a request to see the status, principal, and raw JSON here.
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

function Field({
  label,
  value,
  onChange,
}: {
  label: string;
  value: string;
  onChange: (next: string) => void;
}) {
  return (
    <label className="block">
      <span className="text-xs font-medium text-slate-500">{label}</span>
      <input
        value={value}
        spellCheck={false}
        autoComplete="off"
        onChange={(e) => onChange(e.target.value)}
        className={`${fieldClass} font-mono`}
      />
    </label>
  );
}
