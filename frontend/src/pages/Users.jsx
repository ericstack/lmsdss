import CrudResource from "../components/CrudResource.jsx";

const ACCESS_OPTIONS = [
  { value: 0, label: "Admin" },
  { value: 1, label: "Chief Librarian" },
  { value: 2, label: "Assistant Librarian" },
  { value: 3, label: "Library Staff" },
  { value: 4, label: "Faculty" },
  { value: 5, label: "Student" },
];
const accessLabel = (v) => ACCESS_OPTIONS.find((o) => o.value === v)?.label ?? v;

export default function Users() {
  return (
    <CrudResource
      title="User"
      endpoint="/users/"
      searchPlaceholder="Search username…"
      newLabel="+ New User"
      nameOf={(r) => r.username}
      columns={[
        { key: "username", label: "Username" },
        { key: "access", label: "Access", render: (r) => accessLabel(r.access) },
        {
          key: "active", label: "Status",
          render: (r) => (
            <span className={`badge ${r.active ? "ok" : "bad"}`}>{r.active ? "Active" : "Inactive"}</span>
          ),
        },
      ]}
      fields={[
        { name: "username", label: "Username", type: "text", required: true },
        { name: "access", label: "Access Level", type: "select", options: ACCESS_OPTIONS },
        { name: "department", label: "Department", type: "select", optionsEndpoint: "/departments/", optionLabel: "department_name" },
        { name: "password", label: "Password (leave blank to keep)", type: "password" },
        { name: "active", label: "Active", type: "checkbox" },
      ]}
    />
  );
}
