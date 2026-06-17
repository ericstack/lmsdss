import { useEffect, useState } from "react";
import { api } from "../api/client";

const CARDS = [
  { key: "total_books", label: "Titles in Catalog" },
  { key: "total_copies", label: "Total Copies" },
  { key: "active_borrowings", label: "Active Borrowings" },
  { key: "overdue", label: "Overdue", warn: true },
  { key: "pending_requests", label: "Pending Requests" },
];

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [popular, setPopular] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/dss/summary/").then(setSummary).catch((e) => setError(e.message));
    api("/dss/popular-books/?days=90").then(setPopular).catch(() => {});
  }, []);

  return (
    <div>
      <h2>Dashboard</h2>
      {error && <p className="error">{error}</p>}
      <div className="cards">
        {CARDS.map((c) => (
          <div key={c.key} className={`card ${c.warn ? "warn" : ""}`}>
            <div className="value">{summary ? summary[c.key] : "—"}</div>
            <div className="label">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="panel">
        <h3 style={{ marginTop: 0 }}>Most Borrowed (last 90 days)</h3>
        <table>
          <thead>
            <tr>
              <th>Book No</th>
              <th>Title</th>
              <th>Times Borrowed</th>
            </tr>
          </thead>
          <tbody>
            {popular.length === 0 ? (
              <tr>
                <td colSpan={3} className="muted">No borrowing activity yet.</td>
              </tr>
            ) : (
              popular.map((b) => (
                <tr key={b.book__book_no}>
                  <td>{b.book__book_no}</td>
                  <td>{b.book__book_title}</td>
                  <td>{b.times_borrowed}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
