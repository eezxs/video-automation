import { Routes, Route, Navigate } from "react-router-dom";
import { useStore } from "./store";
import Onboarding from "./pages/Onboarding";
import Setup from "./pages/Setup";
import Dashboard from "./pages/Dashboard";
import ContentPreview from "./pages/ContentPreview";
import ScheduleManager from "./pages/ScheduleManager";
import AnalyticsDashboard from "./pages/AnalyticsDashboard";

function App() {
  const { configured } = useStore();
  return (
    <div className="flex min-h-screen flex-col">
      <Routes>
        <Route path="/onboarding" element={<Onboarding />} />
        <Route
          path="/setup"
          element={configured ? <Navigate to="/dashboard" /> : <Setup />}
        />
        <Route
          path="/dashboard"
          element={configured ? <Dashboard /> : <Navigate to="/onboarding" />}
        />
        <Route
          path="/content"
          element={configured ? <ContentPreview /> : <Navigate to="/onboarding" />}
        />
        <Route
          path="/schedule"
          element={configured ? <ScheduleManager /> : <Navigate to="/onboarding" />}
        />
        <Route
          path="/analytics"
          element={configured ? <AnalyticsDashboard /> : <Navigate to="/onboarding" />}
        />
        <Route path="*" element={<Navigate to={configured ? "/dashboard" : "/onboarding"} />} />
      </Routes>
    </div>
  );
}

export default App;
