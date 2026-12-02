export type TableName = "authors" | "books" | "members" | "loans";

export type Action = "list" | "get" | "create" | "update" | "delete";

export interface ApiResponse<T> {
  ok: boolean;
  data: T;
  count: number;
  error: string | null;
}

export interface ApiPayload {
  table: TableName;
  action: Action;
  id?: string;
  data?: Record<string, unknown>;
  filters?: Record<string, string>;
}

export interface FieldOption {
  value: string;
  label: string;
}

export type FieldType = "text" | "number" | "date" | "select" | "relation";

export interface FieldConfig {
  key: string;
  label: string;
  type: FieldType;
  required?: boolean;
  placeholder?: string;
  /** Source table for type: "relation" */
  relation?: TableName;
  /** Field of the related row used as the visible label */
  optionLabel?: string;
  /** Fixed choices for type: "select" */
  options?: FieldOption[];
}

export interface ColumnConfig {
  key: string;
  label: string;
  relation?: TableName;
  optionLabel?: string;
  date?: boolean;
}

export interface TableConfig {
  name: TableName;
  title: string;
  singular: string;
  description: string;
  columns: ColumnConfig[];
  fields: FieldConfig[];
}

export interface DbRow {
  id: string;
  [key: string]: unknown;
}
