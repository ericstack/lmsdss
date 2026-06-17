import CrudResource from "../components/CrudResource.jsx";

const STATUS_OPTIONS = [
  { value: 0, label: "Pending" },
  { value: 1, label: "Approved" },
];

export default function Announcements() {
  return (
    <CrudResource
      title="Announcement"
      endpoint="/announcements/"
      searchPlaceholder="Search title or content…"
      newLabel="+ New Announcement"
      nameOf={(r) => r.title}
      columns={[
        { key: "title", label: "Title" },
        { key: "date", label: "Date", render: (r) => (r.date || "").slice(0, 10) },
        {
          key: "status", label: "Status",
          render: (r) => (
            <span className={`badge ${r.status === 1 ? "ok" : "bad"}`}>
              {r.status === 1 ? "Approved" : "Pending"}
            </span>
          ),
        },
      ]}
      fields={[
        { name: "title", label: "Title", type: "text", required: true },
        { name: "content", label: "Content", type: "textarea" },
        { name: "status", label: "Status", type: "select", options: STATUS_OPTIONS },
      ]}
    />
  );
}
