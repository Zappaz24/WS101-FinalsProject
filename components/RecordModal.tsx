"use client";

import { useEffect, useMemo, useState } from "react";
import { LABEL_FIELDS } from "@/lib/tableConfig";
import type { DbRow, FieldConfig, TableConfig, TableName } from "@/lib/types";

interface Props {
  config: TableConfig;
  mode: "create" | "edit";
  initial: DbRow | null;
  options: Partial<Record<TableName, Record<string, string>>>;
  saving: boolean;
  onSubmit: (data: Record<string, unknown>) => void;
  onClose: () => void;
}

function initialValues(config: TableConfig, row: DbRow | null): Record<string, string> {
  const values: Record<string, string> = {};
  config.fields.forEach((field) => {
    const value = row ? row[field.key] : undefined;
    values[field.key] = value === null || value === undefined ? "" : String(value).slice(0, 10);
  });
  return values;
}

export default function RecordModal({
  config,
  mode,
  initial,
  options,
  saving,
  onSubmit,
  onClose,
}: Props) {
  const [values, setValues] = useState<Record<string, string>>(() =>
    initialValues(config, initial),
  );
  const [validationError, setValidationError] = useState<string | null>(null);

  useEffect(() => {
    setValues(initialValues(config, initial));
    setValidationError(null);
  }, [config, initial]);

  const relationChoices = useMemo(() => {
    const result: Partial<Record<string, { value: string; label: string }[]>> = {};
    config.fields
      .filter((f) => f.type === "relation" && f.relation)
      .forEach((field) => {
        const source = field.relation as TableName;
        const labelKey = field.optionLabel || LABEL_FIELDS[source];
        const map = options[source] || {};
        result[field.key] = Object.keys(map)
          .sort((a, b) => String(map[a]).localeCompare(String(map[b])))
          .map((id) => ({ value: id, label: String(map[id]) || id.slice(0, 8) }));
      });
    return result;
  }, [config.fields, options]);

  function setValue(key: string, value: string) {
    setValues((prev) => ({ ...prev, [key]: value }));
    setValidationError(null);
  }

  function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    const missing = config.fields
      .filter((f) => f.required && !(values[f.key] || "").trim())
      .map((f) => f.label);

    if (missing.length) {
      setValidationError(`Required: ${missing.join(", ")}`);
      return;
    }

    const data: Record<string, unknown> = {};
    config.fields.forEach((field: FieldConfig) => {
      const raw = (values[field.key] || "").trim();
      if (!raw) {
        if (field.required) data[field.key] = raw;
        return;
      }
      if (field.type === "number") {
        const n = Number(raw);
        data[field.key] = Number.isFinite(n) ? n : raw;
      } else {
        data[field.key] = raw;
      }
    });

    onSubmit(data);
  }

  return (
    <div className="overlay" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div className="modal-header">
          <div>
            <p className="eyebrow">{config.title}</p>
            <h2 id="modal-title">
              {mode === "create" ? `New ${config.singular}` : `Edit ${config.singular}`}
            </h2>
          </div>
          <button className="icon-button" onClick={onClose} aria-label="Close" disabled={saving}>
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {config.fields.map((field) => (
              <label className="field" key={field.key}>
                <span>
                  {field.label}
                  {field.required && <em className="required"> *</em>}
                </span>

                {field.type === "select" ? (
                  <select
                    value={values[field.key] || ""}
                    onChange={(e) => setValue(field.key, e.target.value)}
                    disabled={saving}
                  >
                    <option value="">— choose —</option>
                    {field.options?.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                ) : field.type === "relation" ? (
                  <select
                    value={values[field.key] || ""}
                    onChange={(e) => setValue(field.key, e.target.value)}
                    disabled={saving}
                  >
                    <option value="">— choose {config.singular === "loan" ? "one" : field.label.toLowerCase()} —</option>
                    {(relationChoices[field.key] || []).map((choice) => (
                      <option key={choice.value} value={choice.value}>
                        {choice.label}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    type={field.type === "number" ? "number" : field.type === "date" ? "date" : "text"}
                    value={values[field.key] || ""}
                    placeholder={field.placeholder}
                    onChange={(e) => setValue(field.key, e.target.value)}
                    disabled={saving}
                  />
                )}
              </label>
            ))}

            {validationError && <p className="form-error">{validationError}</p>}
          </div>

          <div className="modal-footer">
            <button type="button" className="button ghost" onClick={onClose} disabled={saving}>
              Cancel
            </button>
            <button type="submit" className="button primary" disabled={saving}>
              {saving ? "Saving…" : mode === "create" ? "Create" : "Save changes"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
