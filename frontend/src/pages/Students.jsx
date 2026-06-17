import DataTable from "../components/DataTable.jsx";

const columns = [
  { key: "student_id", label: "Student ID" },
  { key: "student_name", label: "Name" },
  { key: "gender", label: "Gender" },
  { key: "year_level", label: "Year" },
  { key: "contact", label: "Contact" },
  {
    key: "active",
    label: "Status",
    render: (r) => (
      <span className={`badge ${r.active ? "ok" : "bad"}`}>
        {r.active ? "Active" : "Inactive"}
      </span>
    ),
  },
];

export default function Students() {
  return (
    <div>
      <h2>Students</h2>
      <DataTable endpoint="/students/" columns={columns} searchPlaceholder="Search name or student ID…" />
    </div>
  );
}
