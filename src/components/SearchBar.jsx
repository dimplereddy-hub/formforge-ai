import { Search, SlidersHorizontal } from 'lucide-react';

export default function SearchBar({ value, onChange, filter, onFilterChange }) {
  return (
    <div className="glass-card flex flex-col gap-3 rounded-lg p-3 sm:flex-row sm:items-center">
      <label className="relative flex-1">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          className="w-full rounded-lg border border-slate-200 bg-white py-2.5 pl-10 pr-3 text-sm outline-none transition focus:border-primary focus:ring-4 focus:ring-blue-500/10 dark:border-slate-700 dark:bg-slate-950"
          type="search"
          placeholder="Search names, files, emails, or record IDs"
          value={value}
          onChange={(event) => onChange(event.target.value)}
        />
      </label>
      <label className="relative min-w-44">
        <SlidersHorizontal className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <select
          className="w-full appearance-none rounded-lg border border-slate-200 bg-white py-2.5 pl-10 pr-8 text-sm outline-none transition focus:border-primary focus:ring-4 focus:ring-blue-500/10 dark:border-slate-700 dark:bg-slate-950"
          value={filter}
          onChange={(event) => onFilterChange(event.target.value)}
        >
          <option value="all">All records</option>
          <option value="processed">Processed</option>
          <option value="high">High confidence</option>
        </select>
      </label>
    </div>
  );
}
