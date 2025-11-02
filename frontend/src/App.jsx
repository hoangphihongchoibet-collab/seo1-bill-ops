import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './components/layout/MainLayout';
import SimplePage from './pages/SimplePage';
import BrandMappingPage from './pages/BrandMappingPage';
import ActivityLogsPage from './pages/ActivityLogsPage';

// Main App Component - With Tab Navigation
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<SimplePage />} />
          <Route path="/brand-codes" element={<BrandMappingPage />} />
          <Route path="/logs" element={<ActivityLogsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
