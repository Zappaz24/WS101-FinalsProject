"""Generate the importable n8n workflow JSON for the WS101 library project.

Run:  python n8n/build_workflow.py
Output: n8n/library-crud-workflow.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

PREPARE_JS = r'''
// WS101 - normalize the incoming webhook body and build a Supabase REST request.
// Configuration: set n8n environment variables SUPABASE_URL and
// SUPABASE_SERVICE_ROLE_KEY (or edit the two defaults below).
const ALLOWED_TABLES = ['authors', 'books', 'members', 'loans'];

const incoming = $input.first().json;
const body = (incoming && incoming.body && typeof incoming.body === 'object')
  ? incoming.body
  : (incoming || {});

const table  = String(body.table  || '').toLowerCase();
const action = String(body.action || 'list').toLowerCase();
const id     = body.id;
const data   = (body.data && typeof body.data === 'object') ? body.data : {};
const filters = (body.filters && typeof body.filters === 'object') ? body.filters : {};
const select = body.select || '*';

const SUPABASE_URL = String($env.SUPABASE_URL || 'https://YOUR_PROJECT.supabase.co').replace(/\/+$/, '');
const SUPABASE_KEY = String(
  $env.SUPABASE_SERVICE_ROLE_KEY || $env.SUPABASE_ANON_KEY || 'YOUR_SUPABASE_KEY'
);

if (ALLOWED_TABLES.indexOf(table) === -1) {
  throw new Error('Unsupported table: ' + table + '. Use ' + ALLOWED_TABLES.join(', '));
}

const params = ['select=' + encodeURIComponent(select)];
Object.keys(filters).forEach(function (key) {
  const value = filters[key];
  if (value === undefined || value === null || value === '') return;
  const raw = String(value);
  // Allow PostgREST operators such as "gte.due_on", otherwise use equality.
  const finalValue = /^(eq|neq|gt|gte|lt|lte|like|ilike|in|is)\./.test(raw) ? raw : 'eq.' + raw;
  params.push(encodeURIComponent(key) + '=' + encodeURIComponent(finalValue));
});
const queryString = params.join('&');
const baseUrl = SUPABASE_URL + '/rest/v1/' + table;

let method = 'GET';
let url = baseUrl;
let payload = null;

switch (action) {
  case 'list':
    method = 'GET';
    url = baseUrl + '?' + queryString;
    break;
  case 'get':
    if (!id) throw new Error('id is required for the "get" action');
    method = 'GET';
    url = baseUrl + '?id=eq.' + encodeURIComponent(id) + '&select=' + encodeURIComponent(select);
    break;
  case 'create':
    method = 'POST';
    url = baseUrl;
    payload = data;
    break;
  case 'update':
    if (!id) throw new Error('id is required for the "update" action');
    method = 'PATCH';
    url = baseUrl + '?id=eq.' + encodeURIComponent(id);
    payload = data;
    break;
  case 'delete':
    if (!id) throw new Error('id is required for the "delete" action');
    method = 'DELETE';
    url = baseUrl + '?id=eq.' + encodeURIComponent(id);
    break;
  default:
    throw new Error('Unsupported action: ' + action);
}

return [{
  json: {
    table: table,
    action: action,
    method: method,
    url: url,
    payload: payload,
    prefer: 'return=representation',
    apikey: SUPABASE_KEY,
    authorization: 'Bearer ' + SUPABASE_KEY
  }
}];
'''

FORMAT_JS = r'''
// Collect ALL items returned by the HTTP Request node. n8n splits a Supabase
// JSON array into one item per row, so $input.first() would lose every row
// except the first one.
const items = $input.all();
const rawItems = items.map(function (i) { return i.json || {}; });
const first = rawItems[0] || {};
const status = Number(items[0] && items[0].statusCode || first.statusCode || 200);
const isError = status >= 400 || rawItems.some(function (r) {
  return r && (r.error || (r.message && !Array.isArray(r)));
});

let rows = [];
let message = null;

if (isError) {
  const candidate = first.error || first;
  if (typeof candidate === 'string') message = candidate;
  else if (candidate && typeof candidate === 'object') {
    message = String(
      candidate.message || candidate.msg || candidate.hint ||
      candidate.error || candidate.description || ''
    );
  }
  if (!message) message = 'Supabase request failed with status ' + status;
  if (message.length > 400) message = message.slice(0, 400);
} else {
  rawItems.forEach(function (r) {
    if (Array.isArray(r)) rows = rows.concat(r);
    else if (r && Array.isArray(r.data)) rows = rows.concat(r.data);
    else if (r && typeof r === 'object') rows.push(r);
  });
}

return [{
  json: {
    ok: !isError,
    count: rows.length,
    data: rows,
    error: message
  }
}];
'''

NOTE = '''HOW TO USE
1. In n8n: Workflows -> Import from File -> choose library-crud-workflow.json.
2. Set environment variables (n8n Settings -> Environments, or your .env file):
   SUPABASE_URL=https://YOUR_PROJECT.supabase.co
   SUPABASE_SERVICE_ROLE_KEY=YOUR_SERVICE_ROLE_KEY
   (Alternatively edit the two defaults at the top of "Prepare Supabase Request".)
3. Activate the workflow. The webhook URL is:
   http://<your-n8n-host>/webhook/library
4. In Next.js set NEXT_PUBLIC_N8N_WEBHOOK_URL to that URL.

Flow: Webhook -> Prepare Request -> Switch (action) -> HTTP Request (Supabase REST)
      -> Format Response -> Respond to Webhook.

Why HTTP Request instead of the Supabase node? It keeps the workflow fully portable
(credential IDs are not embedded in the JSON) and lets one workflow serve 4 tables
and 5 operations with dynamic table names. Both nodes talk to the same Supabase API.
'''


def uid(n: int) -> str:
    return f"a1111111-1111-4111-8111-{n:012d}"


def condition(rule_id: str, value: str) -> dict:
    return {
        "id": rule_id,
        "leftValue": "={{ $json.action }}",
        "rightValue": value,
        "operator": {
            "type": "string",
            "operation": "equals",
            "singleValue": True,
        },
    }


def switch_rule(idx: int, action: str) -> dict:
    return {
        "conditions": {
            "options": {
                "caseSensitive": True,
                "leftValue": "",
                "typeValidation": "strict",
                "version": 2,
            },
            "conditions": [condition(f"rule-{idx}", action)],
            "combinator": "and",
        },
        "renameOutput": True,
        "outputKey": action,
    }


def http_node(name: str, x: int, y: int, send_body: bool) -> dict:
    params = {
        "method": "={{ $json.method }}",
        "url": "={{ $json.url }}",
        "sendHeaders": True,
        "headerParameters": {
            "parameters": [
                {"name": "apikey", "value": "={{ $json.apikey }}"},
                {"name": "Authorization", "value": "={{ $json.authorization }}"},
                {"name": "Content-Type", "value": "application/json"},
                {"name": "Prefer", "value": "={{ $json.prefer }}"},
            ]
        },
        "sendBody": send_body,
        "options": {
            "response": {"response": {"responseFormat": "json"}},
            "timeout": 10000,
        },
    }
    if send_body:
        params["specifyBody"] = "json"
        params["jsonBody"] = "={{ JSON.stringify($json.payload) }}"
    return {
        "parameters": params,
        "id": uid(10 + x // 200),
        "name": name,
        "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2,
        "position": [x, y],
        "onError": "continueRegularOutput",
    }


ACTIONS = ["create", "list", "get", "update", "delete"]
HTTP_NAMES = ["Create Row", "List Rows", "Get Row", "Update Row", "Delete Row"]

nodes = [
    {
        "parameters": {
            "httpMethod": "POST",
            "path": "library",
            "responseMode": "responseNode",
            "options": {"allowedHttpMethods": ["POST", "GET"]},
        },
        "id": uid(1),
        "name": "Webhook - Library API",
        "type": "n8n-nodes-base.webhook",
        "typeVersion": 2,
        "position": [-420, 320],
        "webhookId": "ws101-library-crud-v1",
    },
    {
        "parameters": {"jsCode": PREPARE_JS},
        "id": uid(2),
        "name": "Prepare Supabase Request",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [-180, 320],
    },
    {
        "parameters": {
            "mode": "rules",
            "rules": {"values": [switch_rule(i + 1, a) for i, a in enumerate(ACTIONS)]},
            "options": {},
        },
        "id": uid(3),
        "name": "Route by Action",
        "type": "n8n-nodes-base.switch",
        "typeVersion": 3,
        "position": [60, 320],
    },
]

for i, (name, action) in enumerate(zip(HTTP_NAMES, ACTIONS)):
    nodes.append(http_node(name, 320, -140 + i * 200, action in ("create", "update")))

nodes += [
    {
        "parameters": {"jsCode": FORMAT_JS},
        "id": uid(30),
        "name": "Format Response",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [580, 320],
    },
    {
        "parameters": {
            "respondWith": "json",
            "responseBody": "={{ JSON.stringify($json) }}",
            "options": {"responseCode": 200},
        },
        "id": uid(31),
        "name": "Respond to Webhook",
        "type": "n8n-nodes-base.respondToWebhook",
        "typeVersion": 1.1,
        "position": [820, 320],
    },
    {
        "parameters": {
            "content": NOTE,
            "height": 620,
            "width": 420,
            "color": 5,
        },
        "id": uid(32),
        "name": "Read me - Setup",
        "type": "n8n-nodes-base.stickyNote",
        "typeVersion": 1,
        "position": [-460, -260],
    },
]

connections = {
    "Webhook - Library API": {
        "main": [[{"node": "Prepare Supabase Request", "type": "main", "index": 0}]]
    },
    "Prepare Supabase Request": {
        "main": [[{"node": "Route by Action", "type": "main", "index": 0}]]
    },
    "Route by Action": {
        "main": [
            [{"node": HTTP_NAMES[i], "type": "main", "index": 0}]
            for i in range(5)
        ]
    },
}

for name in HTTP_NAMES:
    connections[name] = {
        "main": [[{"node": "Format Response", "type": "main", "index": 0}]]
    }

connections["Format Response"] = {
    "main": [[{"node": "Respond to Webhook", "type": "main", "index": 0}]]
}

workflow = {
    "name": "WS101 Library - Unified CRUD Webhook",
    "nodes": nodes,
    "connections": connections,
    "settings": {"executionOrder": "v1"},
    "active": False,
    "pinData": {},
    "meta": {"templateCredsSetupCompleted": False},
}

out = HERE / "library-crud-workflow.json"
out.write_text(json.dumps(workflow, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {out} ({len(nodes)} nodes)")
