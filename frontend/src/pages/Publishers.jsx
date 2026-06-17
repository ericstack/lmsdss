import CrudResource from "../components/CrudResource.jsx";

export default function Publishers() {
  return (
    <CrudResource
      title="Publisher"
      endpoint="/publishers/"
      searchPlaceholder="Search publisher…"
      newLabel="+ New Publisher"
      nameOf={(r) => r.publisher_name}
      columns={[
        { key: "id", label: "ID" },
        { key: "publisher_name", label: "Name" },
      ]}
      fields={[
        { name: "publisher_name", label: "Publisher Name", type: "text", required: true },
      ]}
    />
  );
}
