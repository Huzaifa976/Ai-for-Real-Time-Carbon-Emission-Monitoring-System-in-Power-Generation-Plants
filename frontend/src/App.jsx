import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import LiveMonitoring from './pages/LiveMonitoring';
import Predictions from './pages/Predictions';
import AlertsPage from './pages/AlertsPage';
import Reports from './pages/Reports';
import AISuggestions from './pages/AISuggestions';
import AIResearchLab from './pages/AIResearchLab';

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="live-monitoring" element={<LiveMonitoring />} />
        <Route path="predictions" element={<Predictions />} />
        <Route path="alerts" element={<AlertsPage />} />
        <Route path="reports" element={<Reports />} />
        <Route path="suggestions" element={<AISuggestions />} />
        <Route path="research-lab" element={<AIResearchLab />} />
      </Route>
    </Routes>
  );
}

export default App;
