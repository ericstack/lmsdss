import CrudResource from "../components/CrudResource.jsx";

export default function Faculty() {
  return (
    <CrudResource
      title="Faculty"
      endpoint="/faculty/"
      searchPlaceholder="Search faculty no or name…"
      newLabel="+ New Faculty"
      nameOf={(r) => r.faculty_name}
      columns={[
        { key: "faculty_no", label: "Faculty No" },
        { key: "faculty_name", label: "Name" },
        { key: "contact", label: "Contact" },
        {
          key: "active", label: "Status",
          render: (r) => (
            <span className={`badge ${r.active ? "ok" : "bad"}`}>{r.active ? "Active" : "Inactive"}</span>
          ),
        },
      ]}
      fields={[
        { name: "faculty_no", label: "Faculty No", type: "text", required: true },
        { name: "faculty_name", label: "Full Name", type: "text", required: true },
        { name: "department", label: "Department", type: "select", optionsEndpoint: "/departments/", optionLabel: "department_name" },
        { name: "contact", label: "Contact", type: "text" },
        { name: "passcode", label: "Passcode (leave blank to keep)", type: "password" },
        { name: "active", label: "Active", type: "checkbox" },
      ]}
    />
  );
}
