"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import RecordModal from "@/components/RecordModal";
import { createRow, deleteRow, listRows, updateRow } from "@/lib/api";
import { LABEL_FIELDS, TABLES } from "@/lib/tableConfig";
import type { ColumnConfig, DbRow, TableConfig, TableName } from "@/lib/types";

type OptionMap = Partial<Record<TableName, Record<string, string>>>;
type Toast = { kind: "ok" | "error"; text: string };

export default function Home() {
  const [activeName, setActiveName] = useState<TableName>("authors");
  const config = TABLES.find((t) => t.name === activeName) as TableConfig;

  const [rows, setRows] = useState<DbRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  const [modal, setModal] = useState<{ mode: "create" | "edit"; row: DbRow | null } | null>(null);
  const [saving, setSaving] = useState(false);
  const [pendingDelete, setPendingDelete] = useState<DbRow | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [options, setOptions] = useState<OptionMap>({});
  const [toast, setToast] = useState<Toast | null>(null);

  const loadRows = useCallback(async () => {
    setLoading(true);
    setError(null);
    const result = await listRows<DbRow[]>(activeName);
    if (result.ok) {
      setRows(Array.isArray(result.data) ? result.data : []);
    } else {
      setRows([]);
      setError(result.error || "Could not load rows.");
    }
    setLoading(false);
  }, [activeName]);

  useEffect(() => {
    void loadRows();
  }, [loadRows, reloadKey]);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 4000);
    return () => window.clearTimeout(timer);
  }, [toast]);

  async function ensureOptions(tables: TableName[]) {
    for (const table of tables) {
      if (options[table]) continue;
      const labelKey = LABEL_FIELDS[table];
      const result = await listRows<DbRow[]>(table);
      if (result.ok && Array.isArray(result.data)) {
        const map: Record<string, string> = {};
        result.data.forEach((row) => {
          map[String(row.id)] = String(row[labelKey] ?? String(row.id).slice(0, 8));
        });
        setOptions((prev) => ({ ...prev, [table]: map }));
      }
    }
  }

  const relationTables = useMemo(
    () => Array.from(new Set(config.fields.filter((f) => f.type === "relation" && f.relation).map((f) => f.relation as TableName))),
    [config],
  );

  function openCreate() {
    setModal({ mode: "create", row: null });
    void ensureOptions(relationTables);
  }

  function openEdit(row: DbRow) {
    setModal({ mode: "edit", row });
    void ensureOptions(relationTables);
  }

  async function submitForm(data: Record<string, unknown>) {
    if (!modal) return;
    setSaving(true);
    const result =
      modal.mode === "create"
        ? await createRow<DbRow[]>(activeName, data)
        : await updateRow<DbRow[]>(activeName, modal.row!.id, data);
    setSaving(false);

    if (result.ok) {
      setModal(null);
      setToast({ kind: "ok", text: `${config.singular} ${modal.mode === "create" ? "created" : "updated"} successfully.` });
      setReloadKey((n) => n + 1);
    } else {
      setToast({ kind: "error", text: result.error || "Save failed." });
    }
  }

  async function confirmDelete() {
    if (!pendingDelete) return;
    setDeleting(true);
    const result = await deleteRow<DbRow[]>(activeName, pendingDelete.id);
    setDeleting(false);
    setPendingDelete(null);
    if (result.ok) {
      setToast({ kind: "ok", text: `${config.singular} deleted.` });
      setReloadKey((n) => n + 1);
    } else {
      setToast({ kind: "error", text: result.error || "Delete failed." });
    }
  }

  function displayValue(column: ColumnConfig, row: DbRow) {
    const value = row[column.key];
    if (value === null || value === undefined || value === "") {
      return <span className="muted">—</span>;
    }
    if (column.relation && options[column.relation]?.[String(value)]) {
      return options[column.relation]![String(value)];
    }
    if (column.key === "status") {
      return <span className={`badge status-${String(value)}`}>{String(value)}</span>;
    }
    if (column.date) return String(value).slice(0, 10);
    return String(value);
  }

  const filteredRows = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return rows;
    return rows.filter((row) => Object.values(row).join(" ").toLowerCase().includes(needle));
  }, [rows, query]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">W</div>
          <div>
            <strong>Mini Book Study</strong>
            <span>Library management · WS101</span>
          </div>
        </div>

        <p className="nav-label">TABLES</p>
        <nav className="nav">
          {TABLES.map((table, index) => (
            <button
              key={table.name}
              className={`nav-item ${table.name === activeName ? "active" : ""}`}
              onClick={() => {
                setActiveName(table.name);
                setQuery("");
                setError(null);
              }}
            >
              <span className="nav-index">{String(index + 1).padStart(2, "0")}</span>
              <span>{table.title}</span>
              <span className="nav-arrow">›</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-card">
          <p className="eyebrow">DATA FLOW</p>
          <div className="flow-line"><span>1</span> Next.js sends JSON</div>
          <div className="flow-line"><span>2</span> n8n webhook routes it</div>
          <div className="flow-line"><span>3</span> Supabase executes</div>
          <div className="flow-line"><span>4</span> JSON returns to UI</div>
        </div>

        <div className="sidebar-foot">No Supabase client in Next.js ✓</div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">FULL CRUD DEMO</p>
            <h1>{config.title}</h1>
            <p className="subtitle">{config.description}</p>
          </div>
          <div className="stack-pills">
            <span className="pill">Next.js</span>
            <span className="pill-arrow">→</span>
            <span className="pill">n8n</span>
            <span className="pill-arrow">→</span>
            <span className="pill">Supabase</span>
          </div>
        </header>

        <section className="stats">
          <div className="stat">
            <span className="stat-label">Records</span>
            <strong>{loading ? "…" : rows.length}</strong>
            <span className="stat-hint">in {config.title.toLowerCase()}</span>
          </div>
          <div className="stat">
            <span className="stat-label">Operations</span>
            <strong>5</strong>
            <span className="stat-hint">create · read · update · delete · get</span>
          </div>
          <div className="stat">
            <span className="stat-label">Tables</span>
            <strong>4</strong>
            <span className="stat-hint">connected through one webhook</span>
          </div>
        </section>

        {error && (
          <div className="banner error-banner">
            <span className="banner-icon">!</span>
            <div>
              <strong>Cannot load data</strong>
              <p>{error}</p>
            </div>
            <button className="button small ghost" onClick={() => setReloadKey((n) => n + 1)}>
              Retry
            </button>
          </div>
        )}

        <section className="panel">
          <div className="panel-header">
            <div>
              <h2>All {config.title.toLowerCase()}</h2>
              <p>Read from Supabase through the n8n webhook.</p>
            </div>
            <div className="toolbar">
              <input
                className="search"
                type="search"
                placeholder="Filter rows…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <button className="button ghost" onClick={() => setReloadKey((n) => n + 1)} disabled={loading}>
                ↻ Refresh
              </button>
              <button className="button primary" onClick={openCreate}>
                + New {config.singular}
              </button>
            </div>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  {config.columns.map((column) => (
                    <th key={column.key}>{column.label}</th>
                  ))}
                  <th className="right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr>
                    <td colSpan={config.columns.length + 2} className="table-state">
                      <span className="spinner" /> Loading from n8n…
                    </td>
                  </tr>
                ) : filteredRows.length === 0 ? (
                  <tr>
                    <td colSpan={config.columns.length + 2} className="table-state">
                      No records found. Use “New {config.singular}” to create one.
                    </td>
                  </tr>
                ) : (
                  filteredRows.map((row) => (
                    <tr key={String(row.id)}>
                      <td className="mono muted" title={String(row.id)}>{String(row.id).slice(0, 8)}</td>
                      {config.columns.map((column) => (
                        <td key={column.key}>{displayValue(column, row)}</td>
                      ))}
                      <td className="right">
                        <button className="button tiny ghost" onClick={() => openEdit(row)}>Edit</button>
                        <button className="button tiny danger" onClick={() => setPendingDelete(row)}>Delete</button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="panel-footer">
            Showing {filteredRows.length} of {rows.length} rows · source: n8n webhook
          </div>
        </section>

        <footer className="page-footer">
          Mini Book Study · Next.js App Router + n8n webhooks + Supabase PostgreSQL · live demonstration
        </footer>
      </main>

      {modal && (
        <RecordModal
          config={config}
          mode={modal.mode}
          initial={modal.row}
          options={options}
          saving={saving}
          onSubmit={submitForm}
          onClose={() => !saving && setModal(null)}
        />
      )}

      {pendingDelete && (
        <div className="overlay" onMouseDown={(e) => e.target === e.currentTarget && !deleting && setPendingDelete(null)}>
          <div className="modal confirm" role="dialog" aria-modal="true">
            <div className="confirm-icon">!</div>
            <h2>Delete this {config.singular}?</h2>
            <p>This sends a DELETE request to the n8n webhook. The row will be removed from Supabase.</p>
            <div className="confirm-actions">
              <button className="button ghost" onClick={() => setPendingDelete(null)} disabled={deleting}>
                Cancel
              </button>
              <button className="button danger-solid" onClick={confirmDelete} disabled={deleting}>
                {deleting ? "Deleting…" : "Yes, delete"}
              </button>
            </div>
          </div>
        </div>
      )}

      {toast && <div className={`toast ${toast.kind}`}>{toast.text}</div>}
    </div>
  );
}
