import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import MainLayout from './components/layout/MainLayout';
import SimplePage from './pages/SimplePage';
import BrandMappingPage from './pages/BrandMappingPage';
import ActivityLogsPage from './pages/ActivityLogsPage';
import ManualInvoicePage from './pages/ManualInvoicePage';

// Main App Component - With Tab Navigation
function App() {
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
          success: {
            duration: 3000,
            iconTheme: {
              primary: '#10b981',
              secondary: '#fff',
            },
          },
          error: {
            duration: 4000,
            iconTheme: {
              primary: '#ef4444',
              secondary: '#fff',
            },
          },
        }}
      />
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<SimplePage />} />
          <Route path="/manual-invoice" element={<ManualInvoicePage />} />
          <Route path="/brand-codes" element={<BrandMappingPage />} />
          <Route path="/logs" element={<ActivityLogsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
