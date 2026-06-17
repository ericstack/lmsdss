import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext.jsx";
import Layout from "./components/Layout.jsx";
import Login from "./pages/Login.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Books from "./pages/Books.jsx";
import Students from "./pages/Students.jsx";
import Borrowings from "./pages/Borrowings.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Authors from "./pages/Authors.jsx";
import Catalogues from "./pages/Catalogues.jsx";
import Publishers from "./pages/Publishers.jsx";
import Faculty from "./pages/Faculty.jsx";
import Users from "./pages/Users.jsx";
import Announcements from "./pages/Announcements.jsx";
import MemberDashboard from "./pages/MemberDashboard.jsx";

function Protected({ children }) {
  const { isAuthed, loading } = useAuth();
  if (loading) return null;
  return isAuthed ? children : <Navigate to="/login" replace />;
}

export default function App() {
  const { isAuthed, user, loading } = useAuth();

  // Members (faculty/student) get a dedicated, read-only dashboard.
  if (isAuthed && !loading && user?.is_member) {
    return (
      <Routes>
        <Route path="*" element={<MemberDashboard />} />
      </Routes>
    );
  }

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <Protected>
            <Layout />
          </Protected>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="books" element={<Books />} />
        <Route path="authors" element={<Authors />} />
        <Route path="catalogues" element={<Catalogues />} />
        <Route path="publishers" element={<Publishers />} />
        <Route path="students" element={<Students />} />
        <Route path="faculty" element={<Faculty />} />
        <Route path="users" element={<Users />} />
        <Route path="borrowings" element={<Borrowings />} />
        <Route path="announcements" element={<Announcements />} />
        <Route path="recommendations" element={<Recommendations />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
