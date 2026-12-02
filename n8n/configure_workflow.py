"""Create a local, credential-bearing copy of the workflow for n8n Cloud.

Usage (PowerShell):
  $env:SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
  $env:SUPABASE_SERVICE_ROLE_KEY = "YOUR_KEY"
  python n8n/configure_workflow.py

Output: n8n/library-crud-workflow.configured.json  (git-ignored, never commit)
"""
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "library-crud-workflow.json"
OUTPUT = HERE / "library-crud-workflow.configured.json"

url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()

if not url.startswith("https://") or not key:
    raise SystemExit("Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY environment variables first.")

workflow = json.loads(SOURCE.read_text(encoding="utf-8"))
node = next(n for n in workflow["nodes"] if n["name"] == "Prepare Supabase Request")
js = node["parameters"]["jsCode"]

replacements = {
    "'https://YOUR_PROJECT.supabase.co'": repr(url),
    "'YOUR_SUPABASE_KEY'": repr(key),
}
for old, new in replacements.items():
    if old not in js:
        raise SystemExit(f"Expected placeholder not found in Code node: {old}")
    js = js.replace(old, new)

# n8n Cloud blocks $env access inside Code nodes (N8N_BLOCK_ENV_ACCESS_IN_NODE).
# Values are already baked in above, so remove the env lookups entirely.
for name in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_ANON_KEY"):
    js = js.replace(f"$env.{name} || ", "")

if "$env." in js:
    raise SystemExit("A $env reference remains in the Code node; n8n Cloud will reject it.")

node["parameters"]["jsCode"] = js
workflow["name"] = "WS101 Library - Unified CRUD Webhook (configured)"
OUTPUT.write_text(json.dumps(workflow, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

print(f"Wrote {OUTPUT}")
print("This file contains a secret and is git-ignored. Import it into n8n, then do not commit it.")
