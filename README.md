# Mini Book Study – Library Management System (WS101)

Full CRUD demo for **Web Systems and Technologies 1**.

```
Next.js (App Router)  ──HTTP/webhook──▶  n8n workflow  ──Supabase REST──▶  Supabase PostgreSQL
                      ◀──JSON response──                ◀──query result──
```

> **No `@supabase/supabase-js` in this project.** The only data-access code is `lib/api.ts`, which calls one n8n webhook.

---

## 1. Project structure

| Path | Purpose |
| :--- | :--- |
| `app/page.tsx` | Main UI: table navigation, list, create, edit, delete, search, states |
| `app/globals.css` | Responsive styling |
| `components/RecordModal.tsx` | Dynamic create/edit form (relation dropdowns included) |
| `lib/api.ts` | The **only** `fetch()` layer; points to the n8n webhook |
| `lib/tableConfig.ts` | Declarative column/field config for the four tables |
| `lib/types.ts` | Shared TypeScript types |
| `supabase/schema.sql` | 4 tables, constraints, indexes, seed data |
| `n8n/library-crud-workflow.json` | Importable single n8n workflow |
| `n8n/build_workflow.py` | Regenerates the workflow JSON (optional) |
| `presentation/WS101_Library_System_Presentation.pdf` | 12-slide presentation |
| `presentation/build_presentation.py` | Regenerates the PDF (requires `reportlab`) |

---

## 2. Setup (do this before the demo)

### A. Supabase
1. Create a free project at [supabase.com](https://supabase.com).
2. Open **SQL Editor → New query**, paste all of `supabase/schema.sql`, and run it.
3. This creates: `authors`, `books`, `members`, `loans` and inserts sample rows.
4. In **Project Settings → API**, copy the **Project URL** and the **`service_role` key** (or the `anon` key if you enable appropriate RLS policies).

### B. n8n

**Self-hosted n8n** (env vars work in Code nodes):
1. Go to **Workflows → Import from File** → select `n8n/library-crud-workflow.json`.
2. Set two environment variables before starting n8n:
   ```text
   SUPABASE_URL=https://YOUR_PROJECT.supabase.co
   SUPABASE_SERVICE_ROLE_KEY=YOUR_SERVICE_ROLE_KEY
   ```
3. **Activate** the workflow and copy the `/webhook/library` production URL.

**n8n Cloud** (what this demo uses): Cloud blocks `$env` access inside Code nodes, so generate a configured copy instead:
```powershell
$env:SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
$env:SUPABASE_SERVICE_ROLE_KEY = "YOUR_SERVICE_ROLE_KEY"
python n8n/configure_workflow.py
```
Import the generated `n8n/library-crud-workflow.configured.json` into n8n Cloud and activate it. That file contains your key and is **git-ignored** — never commit it.

> The workflow uses n8n's **HTTP Request** node against Supabase's public PostgREST API (`/rest/v1/...`). It hits the same database as the Supabase node, but the exported JSON stays portable (no credential IDs are embedded) and one node can serve any table name.
>
> Note: the HTTP Request node splits a Supabase JSON array into one item per row, so `Format Response` deliberately reads `$input.all()`. Using `$input.first()` there would silently return only the first row.

### C. Next.js
```powershell
npm install
cp .env.example .env
# edit .env: NEXT_PUBLIC_N8N_WEBHOOK_URL=http://<your-n8n-host>/webhook/library
npm run dev
```
Open <http://localhost:3000>. Verify with `npm run build` before presenting.

---

## 3. Webhook contract

Single webhook: `POST /webhook/library`

**Request body**

```json
{
  "table": "books",
  "action": "create",
  "id": null,
  "data": { "title": "New Book", "author_id": "…", "copies_available": 3 },
  "filters": {}
}
```

| `action` | HTTP method | Meaning |
| :--- | :--- | :--- |
| `list` | GET | Read all rows (`filters` optional, e.g. `{"status":"eq.borrowed"}`) |
| `get` | GET | Read one row by `id` |
| `create` | POST | Insert `data` |
| `update` | PATCH | Update row `id` with `data` |
| `delete` | DELETE | Delete row `id` |

**Response body (always the same shape)**

```json
{ "ok": true, "count": 1, "data": [ … ], "error": null }
```

On failure: `{ "ok": false, "count": 0, "data": [], "error": "message" }` — the UI shows an error banner with a Retry button instead of crashing.

---

## 4. Database design

- **authors** (id, name, nationality, birth_year)
- **books** (id, title, **author_id → authors**, isbn UNIQUE, published_year, genre, copies_available)
- **members** (id, full_name, email UNIQUE, phone, joined_on)
- **loans** (id, **book_id → books**, **member_id → members**, borrowed_on, due_on, returned_on, status CHECK)

Primary keys are UUIDs; foreign keys use `ON DELETE CASCADE`; indexes exist on all foreign keys; seed data is included.

---

## 5. Live demo script (10 + 5 minutes)

| Time | Show |
| :--- | :--- |
| 0:00–1:00 | Architecture slide / whiteboard: Next.js → n8n → Supabase; emphasize "no Supabase client". |
| 1:00–4:00 | **CRUD on all tables**: create an author, create a book choosing that author, edit a member, create a loan, delete the loan. |
| 4:00–6:00 | Switch to n8n: webhook, Code node, Switch router, HTTP branches, execution log for the last click. |
| 6:00–8:00 | Supabase Table Editor: rows changing live; point out PK/FK columns and constraints. |
| 8:00–10:00 | Recap + error state (stop n8n briefly → Retry banner), response envelope, rubric. |
| 10:00–15:00 | Q&A — see slide 10 of the PDF for prepared answers. |

The full slide deck is `presentation/WS101_Library_System_Presentation.pdf` (12 slides, 16:9).

To rebuild the PDF after editing slides:
```powershell
python -m pip install reportlab
python presentation/build_presentation.py
python n8n/build_workflow.py   # optional: regenerate the workflow JSON
```

---

## 6. Troubleshooting

- **"Cannot reach n8n"** — confirm the workflow is **Active** and the URL in `.env` is correct; restart `npm run dev` after changing `.env`.
- **CORS error in browser console** — n8n webhooks normally allow cross-origin calls; if your instance restricts them, add `Access-Control-Allow-Origin: *` to the webhook response headers or place a Next.js route handler as a same-origin proxy.
- **`Unsupported table` / `Unsupported action`** — the body must contain a table from `authors, books, members, loans` and one of the five actions.
- **Empty list with `ok: true`** — check that `schema.sql` was executed and that the Supabase URL/key in n8n are correct.
- **Relation dropdown is empty** — check that the related table has rows and that n8n's `list` branch works.

---

## 7. Grading coverage

| Criterion | Points | Where |
| :--- | :---: | :--- |
| Supabase schema (4+ tables) | 15 | `supabase/schema.sql` |
| n8n unified CRUD workflow | 25 | `n8n/library-crud-workflow.json` |
| Next.js frontend (no client) | 25 | `app/`, `components/`, `lib/` |
| Live demo & explanation | 15 | This README + presentation PDF |

**80 points total.**
