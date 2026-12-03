# Exercise the Chokhix API with curl.exe on Windows PowerShell.
# Start the server first:  cd services/api; uvicorn app.main:app --reload
$ErrorActionPreference = "Stop"
$base = if ($env:CHOKHIX_BASE_URL) { $env:CHOKHIX_BASE_URL } else { "http://127.0.0.1:8080" }
$basic = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("demo:demo-password"))

Write-Host "== health/ready =="
curl.exe -s "$base/health/ready"; ""
Write-Host "`n== public (no auth) =="
curl.exe -s "$base/api/v1/public"; ""
Write-Host "`n== basic (valid) =="
curl.exe -s -H "Authorization: Basic $basic" "$base/api/v1/auth/basic"; ""
Write-Host "`n== bearer (invalid -> 401) =="
curl.exe -s -o - -w "`n[HTTP %{http_code}]" -H "Authorization: Bearer wrong" "$base/api/v1/auth/bearer"; ""
Write-Host "`n== apikey (valid) =="
curl.exe -s -H "X-API-Key: demo-api-key" "$base/api/v1/auth/apikey"; ""
Write-Host "`n== custom header (valid) =="
curl.exe -s -H "X-Chokhix-Auth: demo-custom-value" "$base/api/v1/auth/custom-header"; ""
Write-Host "`n== inspect (secrets redacted) =="
curl.exe -s -H "Authorization: Bearer demo-bearer-token" "$base/api/v1/inspect?token=secret&page=2"; ""
Write-Host "`n== history =="
curl.exe -s "$base/admin/api/v1/requests?limit=3"; ""
