import { useEffect, useMemo, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { CheckCircle2, X } from 'lucide-react';
import Navbar from './components/Navbar.jsx';
import Footer from './components/Footer.jsx';
import Home from './pages/Home.jsx';
import Results from './pages/Results.jsx';
import History from './pages/History.jsx';
import Settings from './pages/Settings.jsx';

const sampleResult = {
  id: 'FF-260628-001',
  fileName: 'patient-intake-form.png',
  fileType: 'image/png',
  uploadedAt: '2026-06-28 10:42',
  confidence: 94,
  previewUrl: '',
  ocrText:
    'Patient Name: John Doe\nPhone: 9876543210\nEmail: john@gmail.com\nAddress: Hyderabad\nDate: 2026-06-28\nDepartment: General Medicine',
  data: {
    name: 'John Doe',
    phone: '9876543210',
    email: 'john@gmail.com',
    address: 'Hyderabad',
    date: '2026-06-28',
    department: 'General Medicine',
    recordType: 'Patient intake',
  },
};

export default function App() {
  const [darkMode, setDarkMode] = useState(
    () => localStorage.getItem('formforge-theme') === 'dark'
  );
  const [latestResult, setLatestResult] = useState(sampleResult);
  const [toasts, setToasts] = useState([]);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
    localStorage.setItem('formforge-theme', darkMode ? 'dark' : 'light');
  }, [darkMode]);

  const notify = (message) => {
    const id = crypto.randomUUID();
    setToasts((current) => [...current, { id, message }]);
    window.setTimeout(() => {
      setToasts((current) => current.filter((toast) => toast.id !== id));
    }, 3000);
  };

  const appContext = useMemo(
    () => ({ latestResult, setLatestResult, notify, darkMode, setDarkMode }),
    [latestResult, darkMode]
  );

  return (
    <div className="min-h-screen bg-appBg text-slate-900 transition-colors dark:bg-slate-950 dark:text-slate-100">
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute left-[-12%] top-[-18%] h-[440px] w-[440px] rounded-full bg-blue-500/16 blur-3xl dark:bg-blue-500/12" />
        <div className="absolute right-[-12%] top-[8%] h-[380px] w-[380px] rounded-full bg-violet-500/14 blur-3xl dark:bg-violet-500/12" />
      </div>
      <div className="relative flex min-h-screen flex-col">
        <Navbar darkMode={darkMode} setDarkMode={setDarkMode} />
        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:px-8">
          <Routes>
            <Route path="/" element={<Home app={appContext} />} />
            <Route path="/results" element={<Results app={appContext} />} />
            <Route path="/history" element={<History app={appContext} />} />
            <Route path="/settings" element={<Settings app={appContext} />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        <Footer />
      </div>
      <div className="fixed bottom-5 right-5 z-50 flex w-[calc(100%-2.5rem)] max-w-sm flex-col gap-3">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className="glass-card flex items-center gap-3 rounded-lg px-4 py-3 text-sm"
          >
            <CheckCircle2 className="h-5 w-5 flex-none text-emerald-500" />
            <span className="flex-1 text-slate-700 dark:text-slate-100">{toast.message}</span>
            <button
              className="icon-btn h-8 w-8"
              type="button"
              aria-label="Dismiss notification"
              onClick={() => setToasts((current) => current.filter((item) => item.id !== toast.id))}
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
