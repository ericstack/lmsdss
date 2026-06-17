import { useState } from "react";
import { api } from "../api/client";
import DataTable from "../components/DataTable.jsx";
import Modal from "../components/Modal.jsx";
import ResourceForm from "../components/ResourceForm.jsx";

const GENDER_OPTIONS = [
  { value: "Male", label: "Male" },
  { value: "Female", label: "Female" },
];
const TYPE_OPTIONS = [
  { value: 0, label: "Normal" },
  { value: 1, label: "Deaf/Disfigured" },
  { value: 2, label: "Blind" },
];

const fields = [
  { name: "student_id", label: "Student ID", type: "text", required: true },
  { name: "student_name", label: "Full Name", type: "text", required: true },
  { name: "gender", label: "Gender", type: "select", options: GENDER_OPTIONS },
  { name: "contact", label: "Contact", type: "text" },
  { name: "address", label: "Address", type: "text" },
  { name: "type", label: "Type", type: "select", options: TYPE_OPTIONS },
  { name: "year_level", label: "Year Level", type: "number" },
  { name: "department", label: "Department", type: "select", optionsEndpoint: "/departments/", optionLabel: "department_name" },
  { name: "course", label: "Course", type: "select", optionsEndpoint: "/courses/", optionLabel: "course_name" },
  { name: "passcode", label: "Passcode (leave blank to keep)", type: "password" },
  { name: "active", label: "Active", type: "checkbox" },
];

export default function Students() {
  const [reloadKey, setReloadKey] = useState(0);
  const [editing, setEditing] = useState(null);
  const refresh = () => setReloadKey((k) => k + 1);

  async function remove(row) {
    if (!confirm(`Delete student "${row.student_name}"?`)) return;
    try {
      await api(`/students/${row.id}/`, { method: "DELETE" });
      refresh();
    } catch (e) {
      alert(e.message);
    }
  }

  const columns = [
    { key: "student_id", label: "Student ID" },
    { key: "student_name", label: "Name" },
    { key: "gender", label: "Gender" },
    { key: "year_level", label: "Year" },
    { key: "contact", label: "Contact" },
    {
      key: "active", label: "Status",
      render: (r) => (
        <span className={`badge ${r.active ? "ok" : "bad"}`}>{r.active ? "Active" : "Inactive"}</span>
      ),
    },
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
      <h2>Students</h2>
      <DataTable
        key={reloadKey}
        endpoint="/students/"
        columns={columns}
        searchPlaceholder="Search name or student ID…"
        toolbarRight={<button className="btn" onClick={() => setEditing({})}>+ New Student</button>}
      />
      {editing && (
        <Modal title={editing.id ? "Edit Student" : "New Student"} onClose={() => setEditing(null)}>
          <ResourceForm
            endpoint="/students/"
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
