import DataTable from "../components/DataTable.jsx";

const columns = [
  { key: "book_no", label: "Book No" },
  { key: "book_title", label: "Title" },
  { key: "author_names", label: "Author(s)", render: (r) => (r.author_names || []).join(", ") },
  { key: "publisher_name", label: "Publisher" },
  { key: "copyright_year", label: "Year" },
  { key: "book_copies", label: "Copies" },
  {
    key: "copies_available",
    label: "Available",
    render: (r) => (
      <span className={`badge ${r.copies_available > 0 ? "ok" : "bad"}`}>
        {r.copies_available}
      </span>
    ),
  },
  { key: "status_label", label: "Status" },
];

export default function Books() {
  return (
    <div>
      <h2>Book Catalog</h2>
      <DataTable endpoint="/books/" columns={columns} searchPlaceholder="Search title, book no, ISBN…" />
    </div>
  );
}
