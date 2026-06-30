import { FileText, Image as ImageIcon } from 'lucide-react';

export default function FilePreview({ file, previewUrl, fileName = 'patient-intake-form.png' }) {
  const isPdf = file?.type === 'application/pdf' || fileName.toLowerCase().endsWith('.pdf');

  return (
    <section className="glass-card rounded-lg p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold">Original document</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">{file?.name || fileName}</p>
        </div>
        <span className="grid h-10 w-10 place-items-center rounded-lg bg-blue-50 text-primary dark:bg-blue-950/40 dark:text-blue-200">
          {isPdf ? <FileText className="h-5 w-5" /> : <ImageIcon className="h-5 w-5" />}
        </span>
      </div>
      <div className="grid aspect-[4/3] place-items-center overflow-hidden rounded-lg border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-900">
        {previewUrl && !isPdf ? (
          <img
            className="h-full w-full object-contain"
            src={previewUrl}
            alt="Uploaded form preview"
          />
        ) : (
          <div className="flex flex-col items-center gap-3 px-6 text-center text-slate-500">
            {isPdf ? (
              <FileText className="h-16 w-16 text-secondary" />
            ) : (
              <ImageIcon className="h-16 w-16 text-primary" />
            )}
            <span className="text-sm font-medium">
              {isPdf ? 'PDF preview placeholder' : 'Upload an image to preview it here'}
            </span>
          </div>
        )}
      </div>
    </section>
  );
}
