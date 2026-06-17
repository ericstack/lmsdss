// Issue one or more books to a member in a single request → POST /api/borrowings/.
import { useEffect, useState } from "react";
import { api } from "../api/client";

const today = () => new Date().toISOString().slice(0, 10);
const plusDays = (n) => {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return d.toISOString().slice(0, 10);
};

export default function IssueForm({ onIssued, onCancel }) {
  const [books, setBooks] = useState([]);
  const [memberId, setMemberId] = useState("");
  const [onDate, setOnDate] = useState(today());
  const [dueDate, setDueDate] = useState(plusDays(7));
  const [rows, setRows] = useState([{ book: "", copies: 1 }]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api("/books/?page_size=1000").then((d) => setBooks(d.results ?? d)).catch(() => {});
  }, []);

  const setRow = (i, patch) =>
    setRows((rs) => rs.map((r, j) => (j === i ? { ...r, ...patch } : r)));
  const addRow = () => setRows((rs) => [...rs, { book: "", copies: 1 }]);
  const removeRow = (i) => setRows((rs) => rs.filter((_, j) => j !== i));

  async function submit(e) {
    e.preventDefault();
    setError("");
    const items = rows
      .filter((r) => r.book)
      .map((r) => ({ book: Number(r.book), copies: Number(r.copies) }));
    if (!items.length) return setError("Add at least one book.");
    setBusy(true);
    try {
      await api("/borrowings/", {
        method: "POST",
        body: { member_id: memberId, on_date: onDate, due_date: dueDate, items },
      });
      onIssued();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="resource-form" onSubmit={submit}>
      {error && <p className="error">{error}</p>}
      <div className="field">
        <label>Member ID (student / faculty) *</label>
        <input value={memberId} onChange={(e) => setMemberId(e.target.value)} required />
      </div>
      <div style={{ display: "flex", gap: 12 }}>
        <div className="field" style={{ flex: 1 }}>
          <label>Issue date</label>
          <input type="date" value={onDate} onChange={(e) => setOnDate(e.target.value)} />
        </div>
        <div className="field" style={{ flex: 1 }}>
          <label>Due date</label>
          <input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
        </div>
      </div>

      <label>Books</label>
      {rows.map((r, i) => {
        const b = books.find((x) => String(x.id) === String(r.book));
        return (
          <div key={i} style={{ display: "flex", gap: 8, marginBottom: 8, alignItems: "center" }}>
            <select style={{ flex: 1 }} value={r.book} onChange={(e) => setRow(i, { book: e.target.value })}>
              <option value="">— select book —</option>
              {books.map((bk) => (
                <option key={bk.id} value={bk.id} disabled={bk.copies_available < 1}>
                  {bk.book_no} · {bk.book_title} ({bk.copies_available} avail)
                </option>
              ))}
            </select>
            <input
              type="number" min="1" max={b?.copies_available || 1} style={{ width: 70 }}
              value={r.copies} onChange={(e) => setRow(i, { copies: e.target.value })}
            />
            {rows.length > 1 && (
              <button type="button" className="btn small danger" onClick={() => removeRow(i)}>×</button>
            )}
          </div>
        );
      })}
      <button type="button" className="btn small ghost" onClick={addRow}>+ Add book</button>

      <div className="form-actions">
        <button type="button" className="btn ghost" onClick={onCancel}>Cancel</button>
        <button className="btn" disabled={busy}>{busy ? "Issuing…" : "Issue books"}</button>
      </div>
    </form>
  );
}
