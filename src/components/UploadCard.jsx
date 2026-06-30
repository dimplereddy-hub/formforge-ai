import { useRef, useState } from 'react';
import { UploadCloud, FileUp, Sparkles } from 'lucide-react';
import LoadingSpinner from './LoadingSpinner.jsx';

export default function UploadCard({ file, setFile, onUpload, loading }) {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef(null);

  const handleFiles = (files) => {
    const nextFile = files?.[0];
    if (nextFile) {
      setFile(nextFile);
    }
  };

  return (
    <section className="glass-card rounded-lg p-5">
      <div
        className={`group flex min-h-72 flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 text-center transition ${
          dragging
            ? 'border-primary bg-blue-50/80 dark:bg-blue-950/30'
            : 'border-slate-200 bg-white/60 hover:border-primary/50 dark:border-slate-700 dark:bg-slate-950/40'
        }`}
        onDragEnter={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragOver={(event) => event.preventDefault()}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          handleFiles(event.dataTransfer.files);
        }}
      >
        <div className="relative mb-5">
          <span className="absolute inset-0 rounded-full bg-primary/15 blur-xl transition group-hover:bg-secondary/18" />
          <span className="relative grid h-16 w-16 place-items-center rounded-full bg-gradient-to-br from-primary to-secondary text-white shadow-lg shadow-blue-600/25 animate-float">
            <UploadCloud className="h-8 w-8" />
          </span>
        </div>
        <h2 className="text-xl font-bold tracking-tight">Drop a form to extract structured data</h2>
        <p className="mt-2 max-w-md text-sm leading-6 text-slate-500 dark:text-slate-400">
          Upload scanned paperwork, handwritten forms, or PDFs and preview a CPU-powered OCR
          workflow with mock AI output.
        </p>

        <div className="mt-6 flex flex-col items-center gap-3 sm:flex-row">
          <button className="primary-btn" type="button" onClick={() => inputRef.current?.click()}>
            <FileUp className="h-4 w-4" />
            Choose file
          </button>
          <button
            className="secondary-btn"
            type="button"
            disabled={!file || loading}
            onClick={onUpload}
          >
            <Sparkles className="h-4 w-4" />
            Upload & Extract
          </button>
        </div>

        <input
          ref={inputRef}
          className="hidden"
          type="file"
          accept=".png,.jpg,.jpeg,.pdf,image/png,image/jpeg,application/pdf"
          onChange={(event) => handleFiles(event.target.files)}
        />

        <div className="mt-5 flex flex-wrap justify-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
          {['PNG', 'JPG', 'PDF'].map((format) => (
            <span
              key={format}
              className="rounded-full bg-slate-100 px-3 py-1 dark:bg-slate-800 dark:text-slate-300"
            >
              {format}
            </span>
          ))}
        </div>
        {file && (
          <p className="mt-4 text-sm font-medium text-slate-700 dark:text-slate-200">{file.name}</p>
        )}
      </div>
      {loading && (
        <div className="mt-4">
          <LoadingSpinner />
        </div>
      )}
    </section>
  );
}
