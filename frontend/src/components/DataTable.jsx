// Generic paginated, searchable table backed by a DRF list endpoint.
import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function DataTable({
  endpoint,
  columns,
  searchPlaceholder = "Search…",
  toolbarRight = null,
}) {
  const [rows, setRows] = useState([]);
  const [count, setCount] = useState(0);
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    const qs = new URLSearchParams({ page, ...(search ? { search } : {}) });
    api(`${endpoint}?${qs}`)
      .then((data) => {
        if (!active) return;
        setRows(data.results ?? data);
        setCount(data.count ?? (data.results ?? data).length);
        setError("");
      })
      .catch((e) => active && setError(e.message))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [endpoint, search, page]);

  const pageSize = 25;
  const totalPages = Math.max(1, Math.ceil(count / pageSize));

  return (
    <div>
      <div className="toolbar" style={{ maxWidth: "none", justifyContent: "space-between" }}>
        <input
          style={{ maxWidth: 420 }}
          placeholder={searchPlaceholder}
          value={search}
          onChange={(e) => {
            setPage(1);
            setSearch(e.target.value);
          }}
        />
        {toolbarRight}
      </div>
      {error && <p className="error">{error}</p>}
      <div className="panel" style={{ marginTop: 0 }}>
        <table>
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c.key}>{c.label}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={columns.length} className="muted">Loading…</td>
              </tr>
            ) : rows.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="muted">No records.</td>
              </tr>
            ) : (
              rows.map((row, i) => (
                <tr key={row.id ?? i}>
                  {columns.map((c) => (
                    <td key={c.key}>{c.render ? c.render(row) : row[c.key]}</td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
        <div style={{ display: "flex", gap: 12, alignItems: "center", marginTop: 14 }}>
          <button className="btn small" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            Prev
          </button>
          <span className="muted">
            Page {page} of {totalPages} · {count} records
          </span>
          <button
            className="btn small"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
