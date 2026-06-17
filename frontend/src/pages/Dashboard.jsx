import { useEffect, useState } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { api } from "../api/client";

const CARDS = [
  { key: "total_books", label: "Titles in Catalog" },
  { key: "total_copies", label: "Total Copies" },
  { key: "active_borrowings", label: "Active Borrowings" },
  { key: "overdue", label: "Overdue", warn: true },
  { key: "pending_requests", label: "Pending Requests" },
];

const PIE_COLORS = ["#2c7a4b", "#3b82f6", "#f59e0b", "#ef4444", "#8b5cf6", "#14b8a6", "#64748b"];

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [popular, setPopular] = useState([]);
  const [trend, setTrend] = useState([]);
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/dss/summary/").then(setSummary).catch((e) => setError(e.message));
    api("/dss/popular-books/?days=90").then(setPopular).catch(() => {});
    api("/dss/trend/?days=30").then(setTrend).catch(() => {});
    api("/dss/categories/").then(setCategories).catch(() => {});
  }, []);

  const popularBars = popular.slice(0, 10).map((b) => ({
    name: b.book__book_title?.length > 22 ? b.book__book_title.slice(0, 20) + "…" : b.book__book_title,
    borrows: b.times_borrowed,
  }));
  const trendData = trend.map((d) => ({ ...d, label: d.date.slice(5) })); // MM-DD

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

      <div className="chart-grid">
        <div className="panel">
          <h3 style={{ marginTop: 0 }}>Borrowings — last 30 days</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={trendData} margin={{ left: -20, right: 8, top: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eef2f6" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={4} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="count" stroke="#2c7a4b" strokeWidth={2} dot={false} name="Borrowings" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="panel">
          <h3 style={{ marginTop: 0 }}>Collection by category</h3>
          {categories.length === 0 ? (
            <p className="muted">No category data.</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={categories} dataKey="count" nameKey="category" outerRadius={95} label={(e) => e.category}>
                  {categories.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      <div className="panel">
        <h3 style={{ marginTop: 0 }}>Most borrowed (last 90 days)</h3>
        {popularBars.length === 0 ? (
          <p className="muted">No borrowing activity yet.</p>
        ) : (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={popularBars} margin={{ left: -10, right: 8, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eef2f6" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} angle={-35} textAnchor="end" interval={0} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="borrows" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Times borrowed" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
