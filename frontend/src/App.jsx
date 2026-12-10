import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import Analyzer from './pages/Analyzer';
import { checkHealth } from './services/predictionService';

export default function App() {
  const [apiStatus, setApiStatus] = useState('checking');

  useEffect(() => {
    let mounted = true;
    const verify = () => {
      checkHealth()
        .then((res) => {
          if (mounted) {
            setApiStatus(res?.model_loaded ? 'healthy' : 'offline');
          }
        })
        .catch(() => {
          if (mounted) setApiStatus('offline');
        });
    };
    verify();
    const timer = setInterval(verify, 30000);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, []);

  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <div className="flex min-h-screen flex-col">
        <Navbar apiStatus={apiStatus} />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<Analyzer />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}
