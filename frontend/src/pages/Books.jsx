import { useState } from "react";
import { api } from "../api/client";
import DataTable from "../components/DataTable.jsx";
import Modal from "../components/Modal.jsx";
import ResourceForm from "../components/ResourceForm.jsx";

const STATUS_OPTIONS = [
  { value: 1, label: "New" },
  { value: 2, label: "Archive" },
  { value: 3, label: "Damaged" },
  { value: 4, label: "Lost" },
  { value: 5, label: "Old" },
];

const fields = [
  { name: "book_no", label: "Book No", type: "text", required: true },
  { name: "book_title", label: "Title", type: "text", required: true },
  { name: "isbn", label: "ISBN", type: "text" },
  { name: "copyright_year", label: "Copyright Year", type: "text" },
  { name: "book_copies", label: "Copies", type: "number", required: true },
  { name: "date_receive", label: "Date Received", type: "date" },
  { name: "location", label: "Location / Call No", type: "text" },
  { name: "status", label: "Status", type: "select", options: STATUS_OPTIONS },
  { name: "category", label: "Category", type: "select", optionsEndpoint: "/catalogues/", optionLabel: "name" },
  { name: "publisher", label: "Publisher", type: "select", optionsEndpoint: "/publishers/", optionLabel: "publisher_name" },
  { name: "authors", label: "Author(s)", type: "select", multiple: true, optionsEndpoint: "/authors/", optionLabel: "author_name" },
];

export default function Books() {
  const [reloadKey, setReloadKey] = useState(0);
  const [editing, setEditing] = useState(null); // null | {} (new) | row (edit)

  const refresh = () => setReloadKey((k) => k + 1);

  async function remove(row) {
    if (!confirm(`Delete "${row.book_title}"?`)) return;
    try {
      await api(`/books/${row.id}/`, { method: "DELETE" });
      refresh();
    } catch (e) {
      alert(e.message);
    }
  }

  const columns = [
    { key: "book_no", label: "Book No" },
    { key: "book_title", label: "Title" },
    { key: "author_names", label: "Author(s)", render: (r) => (r.author_names || []).join(", ") },
    { key: "publisher_name", label: "Publisher" },
    { key: "book_copies", label: "Copies" },
    {
      key: "copies_available", label: "Available",
      render: (r) => (
        <span className={`badge ${r.copies_available > 0 ? "ok" : "bad"}`}>{r.copies_available}</span>
      ),
    },
    { key: "status_label", label: "Status" },
    {
      key: "actions", label: "",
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
      <h2>Book Catalog</h2>
      <DataTable
        key={reloadKey}
        endpoint="/books/"
        columns={columns}
        searchPlaceholder="Search title, author, book no, ISBN…"
        toolbarRight={<button className="btn" onClick={() => setEditing({})}>+ New Book</button>}
      />
      {editing && (
        <Modal title={editing.id ? "Edit Book" : "New Book"} onClose={() => setEditing(null)}>
          <ResourceForm
            endpoint="/books/"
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
