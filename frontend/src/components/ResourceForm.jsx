// Config-driven create/edit form bound to a DRF endpoint.
//
// fields: [{ name, label, type, required, options, optionsEndpoint,
//            optionLabel, optionValue, multiple, step }]
//   type: "text" | "number" | "date" | "password" | "textarea" | "select" | "checkbox"
//   options: static [{value,label}]  OR  optionsEndpoint: a DRF list URL
//
// On submit: POST `${endpoint}` for create, PATCH `${endpoint}${initial.id}/` for edit.
import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";

export default function ResourceForm({ endpoint, fields, initial, onSaved, onCancel }) {
  const isEdit = Boolean(initial?.id);
  const [values, setValues] = useState(() => seed(fields, initial));
  const [options, setOptions] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const remoteFields = useMemo(
    () => fields.filter((f) => f.optionsEndpoint),
    [fields]
  );

  useEffect(() => {
    remoteFields.forEach((f) => {
      api(`${f.optionsEndpoint}?page_size=1000`)
        .then((data) => {
          const rows = data.results ?? data;
          setOptions((o) => ({
            ...o,
            [f.name]: rows.map((r) => ({
              value: r[f.optionValue || "id"],
              label: r[f.optionLabel],
            })),
          }));
        })
        .catch(() => {});
    });
  }, [remoteFields]);

  function setField(name, value) {
    setValues((v) => ({ ...v, [name]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    const payload = {};
    for (const f of fields) {
      let v = values[f.name];
      if (f.type === "number") v = v === "" ? null : Number(v);
      if (f.type === "password" && isEdit && !v) continue; // don't blank passwords on edit
      payload[f.name] = v;
    }
    try {
      await api(isEdit ? `${endpoint}${initial.id}/` : endpoint, {
        method: isEdit ? "PATCH" : "POST",
        body: payload,
      });
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="resource-form" autoComplete="off">
      {error && <p className="error">{error}</p>}
      <div className="form-grid">
        {fields.map((f) => (
          // textarea and multi-selects span the full width; everything else is 2-up.
          <div className={`field ${f.type === "textarea" || f.multiple ? "span2" : ""}`} key={f.name}>
            <label>{f.label}{f.required && " *"}</label>
            {renderInput(f, values[f.name], options[f.name], setField)}
          </div>
        ))}
      </div>
      <div className="form-actions">
        <button type="button" className="btn ghost" onClick={onCancel}>Cancel</button>
        <button className="btn" disabled={busy}>
          {busy ? "Saving…" : isEdit ? "Save changes" : "Create"}
        </button>
      </div>
    </form>
  );
}

// Human-friendly placeholder: explicit override, else derived from the label.
function placeholderFor(f) {
  if (f.placeholder) return f.placeholder;
  if (f.type === "select" || f.type === "checkbox") return undefined;
  if (f.type === "date") return undefined;
  return `Enter ${f.label.replace(/\s*\*$/, "").toLowerCase()}`;
}

function seed(fields, initial) {
  const v = {};
  for (const f of fields) {
    const existing = initial?.[f.name];
    if (f.multiple) v[f.name] = existing ?? [];
    else if (f.type === "checkbox") v[f.name] = existing ?? true;
    else v[f.name] = existing ?? (f.type === "select" ? (f.options?.[0]?.value ?? "") : "");
  }
  return v;
}

function renderInput(f, value, remoteOptions, setField) {
  const opts = remoteOptions ?? f.options ?? [];
  switch (f.type) {
    case "textarea":
      return (
        <textarea rows={3} value={value ?? ""} required={f.required}
          placeholder={placeholderFor(f)}
          onChange={(e) => setField(f.name, e.target.value)} />
      );
    case "checkbox":
      return (
        <input type="checkbox" checked={Boolean(value)} style={{ width: "auto" }}
          onChange={(e) => setField(f.name, e.target.checked)} />
      );
    case "select":
      if (f.multiple) {
        return (
          <select multiple value={(value ?? []).map(String)}
            onChange={(e) =>
              setField(f.name, [...e.target.selectedOptions].map((o) => Number(o.value)))
            }>
            {opts.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        );
      }
      return (
        <select value={value ?? ""} required={f.required}
          onChange={(e) => setField(f.name, e.target.value)}>
          <option value="">— select —</option>
          {opts.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      );
    default:
      return (
        <input type={f.type} step={f.step} value={value ?? ""} required={f.required}
          placeholder={placeholderFor(f)} autoComplete="off"
          onChange={(e) => setField(f.name, e.target.value)} />
      );
  }
}
