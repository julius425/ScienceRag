import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "@/components/Layout";
import QueryPage from "@/pages/QueryPage";
import PapersPage from "@/pages/PapersPage";
import KeysPage from "@/pages/KeysPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<QueryPage />} />
          <Route path="papers" element={<PapersPage />} />
          <Route path="keys" element={<KeysPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
