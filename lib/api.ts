import type { Action, ApiPayload, ApiResponse, TableName, DbRow } from "./types";

/**
 * The ONLY data access layer of the application.
 * It talks to the single n8n webhook - never to Supabase directly.
 */
const WEBHOOK_URL =
  process.env.NEXT_PUBLIC_N8N_WEBHOOK_URL || "http://localhost:5678/webhook/library";

export async function callN8n<T>(payload: ApiPayload): Promise<ApiResponse<T>> {
  try {
    const response = await fetch(WEBHOOK_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
    });

    const text = await response.text();
    let parsed: unknown;
    try {
      parsed = text ? JSON.parse(text) : null;
    } catch {
      parsed = null;
    }

    if (parsed && typeof parsed === "object" && "ok" in parsed) {
      return parsed as ApiResponse<T>;
    }

    if (!response.ok) {
      return {
        ok: false,
        data: [] as T,
        count: 0,
        error: `n8n returned HTTP ${response.status}. Check that the workflow is active.`,
      };
    }

    return {
      ok: false,
      data: [] as T,
      count: 0,
      error: "Unexpected response from n8n. See the browser console for details.",
    };
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return {
      ok: false,
      data: [] as T,
      count: 0,
      error: `Cannot reach n8n at ${WEBHOOK_URL}. ${message}`,
    };
  }
}

export function listRows<T>(table: TableName): Promise<ApiResponse<T>> {
  return callN8n<T>({ table, action: "list" });
}

export function createRow<T>(
  table: TableName,
  data: Record<string, unknown>,
): Promise<ApiResponse<T>> {
  return callN8n<T>({ table, action: "create", data });
}

export function updateRow<T>(
  table: TableName,
  id: string,
  data: Record<string, unknown>,
): Promise<ApiResponse<T>> {
  return callN8n<T>({ table, action: "update", id, data });
}

export function deleteRow<T>(table: TableName, id: string): Promise<ApiResponse<T>> {
  return callN8n<T>({ table, action: "delete", id });
}

export const ACTION_LABELS: Record<Action, string> = {
  list: "Read",
  get: "Read one",
  create: "Create",
  update: "Update",
  delete: "Delete",
};

export type { DbRow };
