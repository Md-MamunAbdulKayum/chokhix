"""Export the API's OpenAPI document to packages/api-contracts/openapi.json.

Run from the repository root with the API's virtual environment active, or with
the API importable on PYTHONPATH:

    python scripts/export_openapi.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_DIR = ROOT / "services" / "api"
OUT = ROOT / "packages" / "api-contracts" / "openapi.json"


def main() -> int:
    sys.path.insert(0, str(API_DIR))
    try:
        from app.main import app  # noqa: PLC0415 - imported after path setup
    except ImportError as exc:
        print(f"Could not import the API app: {exc}", file=sys.stderr)
        print("Install it first: cd services/api && pip install -e '.[dev]'", file=sys.stderr)
        return 1

    OUT.write_text(json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
