// Read-only dashboard for member accounts (students/faculty):
// search the catalog, see your borrowed books, and read announcements.
import { useEffect, useState } from "react";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext.jsx";
import AccountModal from "../components/AccountModal.jsx";

export default function MemberDashboard() {
  const { user, logout, updateUser } = useAuth();
  const [showAccount, setShowAccount] = useState(false);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [borrowings, setBorrowings] = useState([]);
  const [announcements, setAnnouncements] = useState([]);

  useEffect(() => {
    api("/borrowings/").then((d) => setBorrowings(d.results ?? d)).catch(() => {});
    api("/announcements/?status=1").then((d) => setAnnouncements(d.results ?? d)).catch(() => {});
  }, []);

  // Debounced book search.
  useEffect(() => {
    if (!query.trim()) { setResults([]); return; }
    let alive = true;
    setSearching(true);
    const t = setTimeout(() => {
      api(`/books/?search=${encodeURIComponent(query)}&page_size=10`)
        .then((d) => { if (alive) setResults(d.results ?? d); })
        .catch(() => { if (alive) setResults([]); })
        .finally(() => { if (alive) setSearching(false); });
    }, 250);
    return () => { alive = false; clearTimeout(t); };
  }, [query]);

  const today = new Date().toISOString().slice(0, 10);

  return (
    <div className="member-wrap">
      <header className="member-top">
        <div>
          <h1>📚 My Library</h1>
          <span className="muted">{user?.username} · {user?.access_label}</span>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <button className="btn ghost" onClick={() => setShowAccount(true)}>My Account</button>
          <button className="btn ghost" onClick={logout}>Log out</button>
        </div>
      </header>

      {showAccount && (
        <AccountModal
          currentUsername={user?.username}
          onClose={() => setShowAccount(false)}
          onSaved={(updated) => { updateUser(updated); setShowAccount(false); }}
        />
      )}

      <div className="member-grid">
        <section className="panel">
          <h3>Search the catalog</h3>
          <input
            placeholder="Search by title, author, book no or ISBN…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            autoFocus
          />
          <div className="search-results">
            {searching && <p className="muted">Searching…</p>}
            {!searching && query && results.length === 0 && <p className="muted">No matches.</p>}
            {results.map((b) => (
              <div className="result-row" key={b.id}>
                <div>
                  <strong>{b.book_title}</strong>
                  <div className="muted">{b.book_no} · {(b.author_names || []).join(", ")}</div>
                </div>
                <span className={`badge ${b.copies_available > 0 ? "ok" : "bad"}`}>
                  {b.copies_available > 0 ? `${b.copies_available} available` : "Out"}
                </span>
              </div>
            ))}
          </div>
        </section>

        <section className="panel">
          <h3>My borrowed books</h3>
          {borrowings.length === 0 ? (
            <p className="muted">You have no borrowings.</p>
          ) : (
            <table>
              <thead>
                <tr><th>Borrow No</th><th>Book(s)</th><th>Due</th><th>Status</th></tr>
              </thead>
              <tbody>
                {borrowings.map((b) => {
                  const overdue = !b.returned && b.due_date < today;
                  return (
                    <tr key={b.id}>
                      <td>{b.borrow_no}</td>
                      <td>{(b.items || []).map((i) => i.book_title).join(", ")}</td>
                      <td>{b.due_date}</td>
                      <td>
                        {b.returned
                          ? <span className="badge ok">Returned</span>
                          : <span className={`badge ${overdue ? "bad" : "ok"}`}>{overdue ? "Overdue" : "Borrowed"}</span>}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </section>

        <section className="panel span-full">
          <h3>Announcements</h3>
          {announcements.length === 0 ? (
            <p className="muted">No announcements.</p>
          ) : (
            announcements.map((a) => (
              <div className="announcement" key={a.id}>
                <div className="ann-head">
                  <strong>{a.title}</strong>
                  <span className="muted">{(a.date || "").slice(0, 10)}</span>
                </div>
                <p>{a.content}</p>
              </div>
            ))
          )}
        </section>
      </div>
    </div>
  );
}
