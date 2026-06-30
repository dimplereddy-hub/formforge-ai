import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock, Database, FileJson, HardDrive, ShieldCheck, WifiOff } from 'lucide-react';
import UploadCard from '../components/UploadCard.jsx';
import FilePreview from '../components/FilePreview.jsx';
import { extractData, getHistory } from '../services/api.js';

export default function Home({ app }) {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [recentUploads, setRecentUploads] = useState([]);

  useEffect(() => {
    getHistory().then((response) => setRecentUploads(response.data.slice(0, 3)));
  }, []);

  useEffect(() => {
    if (!file || file.type === 'application/pdf') {
      setPreviewUrl('');
      return undefined;
    }

    const nextUrl = URL.createObjectURL(file);
    setPreviewUrl(nextUrl);
    return () => URL.revokeObjectURL(nextUrl);
  }, [file]);

  const stats = useMemo(
    () => [
      { label: 'Offline ready', value: 'CPU', icon: HardDrive },
      { label: 'Structured output', value: 'JSON', icon: FileJson },
      { label: 'Local records', value: 'SQLite', icon: Database },
    ],
    []
  );

  const handleUpload = async () => {
    if (!file) {
      app.notify('Choose a PNG, JPG, or PDF first.');
      return;
    }

    setLoading(true);
    const response = await extractData(file);
    app.setLatestResult({ ...response.data, previewUrl });
    setLoading(false);
    app.notify('Document processed with mock AI extraction.');
    navigate('/results');
  };

  return (
    <div className="space-y-8">
      <section className="grid gap-6 lg:grid-cols-[1fr_0.9fr] lg:items-center">
        <div className="space-y-6 py-4">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-sm font-semibold text-primary dark:border-blue-900 dark:bg-blue-950/40 dark:text-blue-200">
            <WifiOff className="h-4 w-4" />
            Offline-first OCR and AI extraction
          </div>
          <div className="max-w-3xl">
            <h1 className="text-4xl font-black tracking-tight text-slate-950 dark:text-white sm:text-5xl lg:text-6xl">
              FormForge AI
            </h1>
            <p className="mt-4 text-lg leading-8 text-slate-600 dark:text-slate-300">
              Convert handwritten and printed forms into clean structured JSON with a fast,
              local-first dashboard ready for FastAPI integration.
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {stats.map(({ label, value, icon: Icon }) => (
              <div key={label} className="glass-card rounded-lg p-4">
                <Icon className="mb-3 h-5 w-5 text-primary" />
                <p className="text-lg font-bold">{value}</p>
                <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
              </div>
            ))}
          </div>
        </div>
        <UploadCard file={file} setFile={setFile} onUpload={handleUpload} loading={loading} />
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.85fr_1fr]">
        <FilePreview file={file} previewUrl={previewUrl} />
        <div className="glass-card rounded-lg p-5">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold">Recent uploads</h2>
              <p className="text-sm text-slate-500 dark:text-slate-400">
                Local mock records from the workspace
              </p>
            </div>
            <Clock className="h-5 w-5 text-secondary" />
          </div>
          <div className="space-y-3">
            {recentUploads.map((item) => (
              <button
                key={item.id}
                type="button"
                className="flex w-full items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white/70 p-4 text-left transition hover:-translate-y-0.5 hover:border-primary/40 dark:border-slate-700 dark:bg-slate-950/50"
                onClick={() => {
                  app.setLatestResult({
                    ...item,
                    ocrText: 'Mock OCR text restored from history.',
                    previewUrl: '',
                  });
                  navigate('/results');
                }}
              >
                <span>
                  <span className="block text-sm font-bold">{item.fileName}</span>
                  <span className="text-xs text-slate-500 dark:text-slate-400">
                    {item.uploadedAt}
                  </span>
                </span>
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-bold text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  {item.confidence}%
                </span>
              </button>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
