// Minimal Node client for the Chokhix API (uses global fetch, Node 18+).
//
// Start the server first:
//   cd services/api && uvicorn app.main:app --reload
//
// Run:
//   node node_client.mjs

const BASE = process.env.CHOKHIX_BASE_URL ?? "http://127.0.0.1:8080";

async function call(method, path, headers = {}) {
  const resp = await fetch(`${BASE}${path}`, { method, headers });
  const text = await resp.text();
  let body = text;
  try {
    body = JSON.stringify(JSON.parse(text), null, 2);
  } catch {
    // leave as text
  }
  console.log(`\n>>> ${method} ${path}  ->  HTTP ${resp.status}`);
  console.log(body);
}

const basic = Buffer.from("demo:demo-password").toString("base64");

await call("GET", "/health/ready");
await call("GET", "/api/v1/public");
await call("GET", "/api/v1/auth/basic", { Authorization: `Basic ${basic}` });
await call("GET", "/api/v1/auth/bearer", { Authorization: "Bearer wrong" });
await call("GET", "/api/v1/auth/bearer", { Authorization: "Bearer demo-bearer-token" });
await call("GET", "/api/v1/auth/apikey", { "X-API-Key": "demo-api-key" });
await call("GET", "/api/v1/auth/custom-header", { "X-Chokhix-Auth": "demo-custom-value" });
await call("GET", "/api/v1/inspect?token=secret&page=2", {
  Authorization: "Bearer demo-bearer-token",
});
await call("GET", "/admin/api/v1/requests?limit=3");
