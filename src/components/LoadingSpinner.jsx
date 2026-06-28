import { ScanLine } from 'lucide-react';

export default function LoadingSpinner({ label = 'Processing document' }) {
  return (
    <div className="flex items-center gap-3 rounded-lg bg-blue-50 px-4 py-3 text-primary dark:bg-blue-950/40 dark:text-blue-200">
      <span className="relative grid h-10 w-10 place-items-center">
        <span className="absolute h-9 w-9 rounded-full bg-primary/20 animate-pulseRing" />
        <span className="grid h-9 w-9 place-items-center rounded-full bg-white shadow-sm dark:bg-slate-900">
          <ScanLine className="h-5 w-5 animate-pulse" />
        </span>
      </span>
      <span className="text-sm font-semibold">{label}</span>
    </div>
  );
}
