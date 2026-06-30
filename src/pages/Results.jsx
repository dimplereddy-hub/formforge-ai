import { Copy, Download, FileDown, FileJson } from 'lucide-react';
import ExtractedDataCard from '../components/ExtractedDataCard.jsx';
import FilePreview from '../components/FilePreview.jsx';

function downloadText(filename, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function toCsv(data) {
  const headers = Object.keys(data);
  const values = Object.values(data).map((value) => `"${String(value).replaceAll('"', '""')}"`);
  return `${headers.join(',')}\n${values.join(',')}`;
}

export default function Results({ app }) {
  const result = app.latestResult;
  const json = JSON.stringify(result.data, null, 2);

  const copyJson = async () => {
    await navigator.clipboard.writeText(json);
    app.notify('JSON copied to clipboard.');
  };

  return (
    <div className="space-y-6">
      <section className="glass-card rounded-lg p-5">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-sm font-semibold text-primary">Extraction results</p>
            <h1 className="mt-1 text-3xl font-black tracking-tight">Structured form output</h1>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
              {result.fileName} · {result.uploadedAt}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              className="primary-btn"
              type="button"
              onClick={() => downloadText('formforge-data.json', json, 'application/json')}
            >
              <FileJson className="h-4 w-4" />
              Export JSON
            </button>
            <button
              className="secondary-btn"
              type="button"
              onClick={() => downloadText('formforge-data.csv', toCsv(result.data), 'text/csv')}
            >
              <FileDown className="h-4 w-4" />
              Export CSV
            </button>
            <button className="secondary-btn" type="button" onClick={copyJson}>
              <Copy className="h-4 w-4" />
              Copy JSON
            </button>
            <button
              className="secondary-btn"
              type="button"
              onClick={() => downloadText('formforge-ocr.txt', result.ocrText, 'text/plain')}
            >
              <Download className="h-4 w-4" />
              Download
            </button>
          </div>
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.82fr_1.18fr]">
        <FilePreview previewUrl={result.previewUrl} fileName={result.fileName} />
        <ExtractedDataCard data={result.data} confidence={result.confidence} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="glass-card rounded-lg p-5">
          <h2 className="mb-3 text-lg font-bold">OCR extracted text</h2>
          <pre className="min-h-64 overflow-auto rounded-lg border border-slate-200 bg-slate-950 p-4 text-sm leading-6 text-slate-100 dark:border-slate-700">
            {result.ocrText}
          </pre>
        </section>
        <section className="glass-card rounded-lg p-5">
          <h2 className="mb-3 text-lg font-bold">Structured JSON viewer</h2>
          <pre className="min-h-64 overflow-auto rounded-lg border border-slate-200 bg-slate-950 p-4 text-sm leading-6 text-blue-100 dark:border-slate-700">
            {json}
          </pre>
        </section>
      </div>
    </div>
  );
}
