// Issue one or more books to a member in a single request → POST /api/borrowings/.
// Member is picked via a searchable combobox over students + faculty; each book
// row is a searchable dropdown over the catalog (showing live availability).
import { useCallback, useState } from "react";
import { api } from "../api/client";
import SearchSelect from "./SearchSelect.jsx";

const today = () => new Date().toISOString().slice(0, 10);
const plusDays = (n) => {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return d.toISOString().slice(0, 10);
};

export default function IssueForm({ onIssued, onCancel }) {
  const [member, setMember] = useState({ id: "", label: "" });
  const [onDate, setOnDate] = useState(today());
  const [dueDate, setDueDate] = useState(plusDays(7));
  const [rows, setRows] = useState([{ book: "", label: "", available: 0, copies: 1 }]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Member typeahead: search students AND faculty, value = member_id string.
  const fetchMembers = useCallback(async (q) => {
    const qs = `?search=${encodeURIComponent(q)}&page_size=10`;
    const [students, faculty] = await Promise.all([
      api(`/students/${qs}`).catch(() => ({ results: [] })),
      api(`/faculty/${qs}`).catch(() => ({ results: [] })),
    ]);
    return [
      ...(students.results ?? []).map((s) => ({
        value: s.student_id, label: `${s.student_id} · ${s.student_name} (student)`,
      })),
      ...(faculty.results ?? []).map((f) => ({
        value: f.faculty_no, label: `${f.faculty_no} · ${f.faculty_name} (faculty)`,
      })),
    ];
  }, []);

  // Book typeahead: search the catalog, disable titles with no copies available.
  const fetchBooks = useCallback(async (q) => {
    const data = await api(`/books/?search=${encodeURIComponent(q)}&page_size=10`);
    return (data.results ?? []).map((b) => ({
      value: b.id,
      available: b.copies_available,
      label: `${b.book_no} · ${b.book_title} (${b.copies_available} avail)`,
      disabled: b.copies_available < 1,
    }));
  }, []);

  const setRow = (i, patch) => setRows((rs) => rs.map((r, j) => (j === i ? { ...r, ...patch } : r)));
  const addRow = () => setRows((rs) => [...rs, { book: "", label: "", available: 0, copies: 1 }]);
  const removeRow = (i) => setRows((rs) => rs.filter((_, j) => j !== i));

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!member.id) return setError("Select a member.");
    const items = rows.filter((r) => r.book).map((r) => ({ book: Number(r.book), copies: Number(r.copies) }));
    if (!items.length) return setError("Add at least one book.");
    setBusy(true);
    try {
      await api("/borrowings/", {
        method: "POST",
        body: { member_id: member.id, on_date: onDate, due_date: dueDate, items },
      });
      onIssued();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="resource-form" onSubmit={submit} autoComplete="off">
      {error && <p className="error">{error}</p>}
      <div className="field">
        <label>Member *</label>
        <SearchSelect
          value={member.id}
          label={member.label}
          placeholder="Search student or faculty by ID or name…"
          fetchOptions={fetchMembers}
          onChange={(opt) => setMember(opt ? { id: opt.value, label: opt.label } : { id: "", label: "" })}
        />
      </div>
      <div className="form-grid">
        <div className="field">
          <label>Issue date</label>
          <input type="date" value={onDate} onChange={(e) => setOnDate(e.target.value)} />
        </div>
        <div className="field">
          <label>Due date</label>
          <input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
        </div>
      </div>

      <label>Books</label>
      {rows.map((r, i) => (
        <div key={i} style={{ display: "flex", gap: 8, marginBottom: 8, alignItems: "center" }}>
          <div style={{ flex: 1 }}>
            <SearchSelect
              value={r.book}
              label={r.label}
              placeholder="Search book by no, title, author or ISBN…"
              fetchOptions={fetchBooks}
              onChange={(opt) =>
                setRow(i, opt
                  ? { book: opt.value, label: opt.label, available: opt.available, copies: 1 }
                  : { book: "", label: "", available: 0, copies: 1 })
              }
            />
          </div>
          <input
            type="number" min="1" max={r.available || 1} style={{ width: 70 }}
            value={r.copies} onChange={(e) => setRow(i, { copies: e.target.value })}
          />
          {rows.length > 1 && (
            <button type="button" className="btn small danger" onClick={() => removeRow(i)}>×</button>
          )}
        </div>
      ))}
      <button type="button" className="btn small ghost" onClick={addRow}>+ Add book</button>

      <div className="form-actions">
        <button type="button" className="btn ghost" onClick={onCancel}>Cancel</button>
        <button className="btn" disabled={busy}>{busy ? "Issuing…" : "Issue books"}</button>
      </div>
    </form>
  );
}
