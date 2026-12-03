// Route table for the dashboard. Each page lives under src/features/*.
import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./components/Layout";
import OverviewPage from "./features/overview/OverviewPage";
import RequestsPage from "./features/requests/RequestsPage";
import SettingsPage from "./features/settings/SettingsPage";
import PlaygroundPage from "./features/playground/PlaygroundPage";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<OverviewPage />} />
        <Route path="requests" element={<RequestsPage />} />
        <Route path="playground" element={<PlaygroundPage />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
