// Self-service account editing: change own username and/or password.
// PATCH /api/auth/me/ — requires the current password to confirm any change.
import { useState } from "react";
import { api } from "../api/client";
import Modal from "./Modal.jsx";

export default function AccountModal({ currentUsername, onClose, onSaved }) {
  const [username, setUsername] = useState(currentUsername || "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (newPassword && newPassword !== confirm) {
      return setError("New password and confirmation do not match.");
    }
    if (!currentPassword) return setError("Enter your current password to confirm.");
    setBusy(true);
    try {
      const body = { current_password: currentPassword };
      if (username && username !== currentUsername) body.username = username;
      if (newPassword) body.new_password = newPassword;
      if (!body.username && !body.new_password) {
        setBusy(false);
        return setError("Change your username or password first.");
      }
      const updated = await api("/auth/me/", { method: "PATCH", body });
      onSaved(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Modal title="My Account" onClose={onClose}>
      <form className="resource-form" onSubmit={submit} autoComplete="off">
        {error && <p className="error">{error}</p>}
        <div className="field">
          <label>Username</label>
          <input value={username} onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter username" autoComplete="off" />
        </div>
        <div className="field">
          <label>New password (leave blank to keep)</label>
          <input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)}
            placeholder="Enter new password" autoComplete="new-password" />
        </div>
        <div className="field">
          <label>Confirm new password</label>
          <input type="password" value={confirm} onChange={(e) => setConfirm(e.target.value)}
            placeholder="Re-enter new password" autoComplete="new-password" />
        </div>
        <div className="field">
          <label>Current password *</label>
          <input type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)}
            placeholder="Confirm with your current password" autoComplete="current-password" required />
        </div>
        <div className="form-actions">
          <button type="button" className="btn ghost" onClick={onClose}>Cancel</button>
          <button className="btn" disabled={busy}>{busy ? "Saving…" : "Save changes"}</button>
        </div>
      </form>
    </Modal>
  );
}
