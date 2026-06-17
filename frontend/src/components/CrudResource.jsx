// Generic list + create/edit/delete page for a DRF resource.
//
// Props:
//   title, endpoint, fields (for ResourceForm), columns (without the actions col),
//   searchPlaceholder, newLabel, nameOf(row) -> string used in the delete prompt.
import { useState } from "react";
import { api } from "../api/client";
import DataTable from "./DataTable.jsx";
import Modal from "./Modal.jsx";
import ResourceForm from "./ResourceForm.jsx";

export default function CrudResource({
  title,
  endpoint,
  fields,
  columns,
  searchPlaceholder = "Search…",
  newLabel = "+ New",
  nameOf = (r) => `#${r.id}`,
}) {
  const [reloadKey, setReloadKey] = useState(0);
  const [editing, setEditing] = useState(null); // null | {} (new) | row (edit)
  const refresh = () => setReloadKey((k) => k + 1);

  async function remove(row) {
    if (!confirm(`Delete ${nameOf(row)}?`)) return;
    try {
      await api(`${endpoint}${row.id}/`, { method: "DELETE" });
      refresh();
    } catch (e) {
      alert(e.message);
    }
  }

  const allColumns = [
    ...columns,
    {
      key: "actions",
      label: "",
      render: (r) => (
        <div className="row-actions">
          <button className="btn small ghost" onClick={() => setEditing(r)}>Edit</button>
          <button className="btn small danger" onClick={() => remove(r)}>Delete</button>
        </div>
      ),
    },
  ];

  return (
    <div>
      <h2>{title}</h2>
      <DataTable
        key={reloadKey}
        endpoint={endpoint}
        columns={allColumns}
        searchPlaceholder={searchPlaceholder}
        toolbarRight={<button className="btn" onClick={() => setEditing({})}>{newLabel}</button>}
      />
      {editing && (
        <Modal title={editing.id ? `Edit ${title}` : `New ${title}`} onClose={() => setEditing(null)}>
          <ResourceForm
            endpoint={endpoint}
            fields={fields}
            initial={editing}
            onCancel={() => setEditing(null)}
            onSaved={() => { setEditing(null); refresh(); }}
          />
        </Modal>
      )}
    </div>
  );
}
