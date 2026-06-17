import CrudResource from "../components/CrudResource.jsx";

export default function Catalogues() {
  return (
    <CrudResource
      title="Catalogue"
      endpoint="/catalogues/"
      searchPlaceholder="Search category…"
      newLabel="+ New Catalogue"
      nameOf={(r) => r.name}
      columns={[
        { key: "catalogue_no", label: "No" },
        { key: "name", label: "Category" },
      ]}
      fields={[
        { name: "catalogue_no", label: "Catalogue No", type: "text" },
        { name: "name", label: "Category Name", type: "text", required: true },
      ]}
    />
  );
}
