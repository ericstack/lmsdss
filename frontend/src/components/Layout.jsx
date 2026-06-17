import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import AccountModal from "./AccountModal.jsx";

const links = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/books", label: "Books" },
  { to: "/authors", label: "Authors" },
  { to: "/catalogues", label: "Catalogues" },
  { to: "/publishers", label: "Publishers" },
  { to: "/students", label: "Students" },
  { to: "/faculty", label: "Faculty" },
  { to: "/users", label: "Users" },
  { to: "/borrowings", label: "Borrowings" },
  { to: "/announcements", label: "Announcements" },
  { to: "/recommendations", label: "DSS: Acquisitions" },
];

export default function Layout() {
  const { user, logout, updateUser } = useAuth();
  const navigate = useNavigate();
  const [showAccount, setShowAccount] = useState(false);

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <div className="layout">
      <nav className="sidebar">
        <h1>📚 Library MS + DSS</h1>
        {links.map((l) => (
          <NavLink key={l.to} to={l.to} end={l.end}>
            {l.label}
          </NavLink>
        ))}
        <div className="spacer" />
        <button className="logout-btn" style={{ marginBottom: 8 }} onClick={() => setShowAccount(true)}>
          My Account
        </button>
        <button className="logout-btn" onClick={handleLogout}>
          Log out
        </button>
      </nav>
      <main className="main">
        <Outlet />
      </main>
      {showAccount && (
        <AccountModal
          currentUsername={user?.username}
          onClose={() => setShowAccount(false)}
          onSaved={(updated) => { updateUser(updated); setShowAccount(false); }}
        />
      )}
    </div>
  );
}
