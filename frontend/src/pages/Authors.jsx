import CrudResource from "../components/CrudResource.jsx";

export default function Authors() {
  return (
    <CrudResource
      title="Author"
      endpoint="/authors/"
      searchPlaceholder="Search author name…"
      newLabel="+ New Author"
      nameOf={(r) => r.author_name}
      columns={[
        { key: "id", label: "ID" },
        { key: "author_name", label: "Name" },
      ]}
      fields={[
        { name: "author_name", label: "Author Name", type: "text", required: true },
      ]}
    />
  );
}
