import { useState } from "react";
import { api } from "../api/client";
import DataTable from "../components/DataTable.jsx";
import Modal from "../components/Modal.jsx";
import IssueForm from "../components/IssueForm.jsx";

export default function Borrowings() {
  // Bump `reloadKey` to force the table to refetch after a return/issue action.
  const [reloadKey, setReloadKey] = useState(0);
  const [busyId, setBusyId] = useState(null);
  const [issuing, setIssuing] = useState(false);

  async function returnBook(id) {
    setBusyId(id);
    try {
      await api(`/borrowings/${id}/return_book/`, { method: "POST" });
      setReloadKey((k) => k + 1);
    } catch (e) {
      alert(e.message);
    } finally {
      setBusyId(null);
    }
  }

  const columns = [
    { key: "borrow_no", label: "Borrow No" },
    { key: "member_id", label: "Member" },
    { key: "on_date", label: "Borrowed" },
    { key: "due_date", label: "Due" },
    { key: "activity_label", label: "Activity" },
    {
      key: "returned",
      label: "Status",
      render: (r) => (
        <span className={`badge ${r.returned ? "ok" : "bad"}`}>
          {r.returned ? "Returned" : "Out"}
        </span>
      ),
    },
    {
      key: "actions",
      label: "",
      render: (r) =>
        r.returned ? null : (
          <button className="btn small" disabled={busyId === r.id} onClick={() => returnBook(r.id)}>
            {busyId === r.id ? "…" : "Return"}
          </button>
        ),
    },
  ];

  return (
    <div>
      <h2>Borrowings</h2>
      <DataTable
        key={reloadKey}
        endpoint="/borrowings/"
        columns={columns}
        searchPlaceholder="Search borrow no or member…"
        toolbarRight={<button className="btn" onClick={() => setIssuing(true)}>+ Issue Books</button>}
      />
      {issuing && (
        <Modal title="Issue Books" onClose={() => setIssuing(false)}>
          <IssueForm
            onCancel={() => setIssuing(false)}
            onIssued={() => { setIssuing(false); setReloadKey((k) => k + 1); }}
          />
        </Modal>
      )}
    </div>
  );
}
