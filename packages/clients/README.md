# Example clients

Small, dependency-light clients that exercise the Chokhix API. Start the server
first (from `services/api`):

```bash
uvicorn app.main:app --reload   # http://127.0.0.1:8080
```

Then run one of:

| Client | File | Run |
| ------ | ---- | --- |
| cURL (bash) | [`curl_examples.sh`](curl_examples.sh) | `bash curl_examples.sh` |
| cURL (PowerShell) | [`curl_examples.ps1`](curl_examples.ps1) | `./curl_examples.ps1` |
| Python | [`python_client.py`](python_client.py) | `python python_client.py` |
| Node | [`node_client.mjs`](node_client.mjs) | `node node_client.mjs` |

All clients target `http://127.0.0.1:8080` by default and use the default local
test credentials. Override the base URL with the `CHOKHIX_BASE_URL` environment
variable where supported.
