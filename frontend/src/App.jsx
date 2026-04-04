import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import UploadPage from './pages/UploadPage';
import Dashboard from './pages/Dashboard';
import './index.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-galaxy">
        <Toaster
          position="top-right"
          toastOptions={{
            style: {
              background: '#1e293b',
              color: '#f1f5f9',
              border: '1px solid rgba(148, 163, 184, 0.2)',
              borderRadius: '12px',
            },
          }}
        />
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/dashboard/:studentId" element={<Dashboard />} />
          <Route path="/dashboard/:studentId/:attemptId" element={<Dashboard />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
