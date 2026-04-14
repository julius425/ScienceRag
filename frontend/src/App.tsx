import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Layout from "@/components/Layout";
import QueryPage from "@/pages/QueryPage";
import PapersPage from "@/pages/PapersPage";
import KeysPage from "@/pages/KeysPage";
import LoginPage from "@/pages/LoginPage";
import { getToken } from "@/lib/api";

function RequireAuth({ children }: { children: React.ReactNode }) {
  if (!getToken()) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          element={
            <RequireAuth>
              <Layout />
            </RequireAuth>
          }
        >
          <Route index element={<QueryPage />} />
          <Route path="papers" element={<PapersPage />} />
          <Route path="keys" element={<KeysPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
