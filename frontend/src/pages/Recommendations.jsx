import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function Recommendations() {
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/dss/recommendations/")
      .then(setRecs)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <h2>Acquisition Recommendations</h2>
      <p className="muted">
        Titles with high borrowing demand relative to copies owned (last 180 days).
        The DSS suggests how many additional copies to acquire.
      </p>
      {error && <p className="error">{error}</p>}
      <div className="panel">
        <table>
          <thead>
            <tr>
              <th>Book No</th>
              <th>Title</th>
              <th>Owned</th>
              <th>Demand</th>
              <th>Demand / Copy</th>
              <th>Suggested +Copies</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={6} className="muted">Analyzing…</td></tr>
            ) : recs.length === 0 ? (
              <tr><td colSpan={6} className="muted">No high-demand titles detected yet.</td></tr>
            ) : (
              recs.map((r) => (
                <tr key={r.book_no}>
                  <td>{r.book_no}</td>
                  <td>{r.book_title}</td>
                  <td>{r.copies_owned}</td>
                  <td>{r.demand}</td>
                  <td>{r.demand_per_copy}</td>
                  <td><span className="badge ok">+{r.suggested_additional_copies}</span></td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
