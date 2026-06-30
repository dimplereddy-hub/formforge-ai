import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Eye, Trash2 } from 'lucide-react';
import SearchBar from '../components/SearchBar.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import { deleteRecord, getHistory } from '../services/api.js';

export default function History({ app }) {
  const navigate = useNavigate();
  const [records, setRecords] = useState([]);
  const [query, setQuery] = useState('');
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getHistory().then((response) => {
      setRecords(response.data);
      setLoading(false);
    });
  }, []);

  const filteredRecords = useMemo(() => {
    return records.filter((record) => {
      const haystack =
        `${record.id} ${record.fileName} ${record.data.name} ${record.data.email} ${record.data.recordType}`.toLowerCase();
      const matchesQuery = haystack.includes(query.toLowerCase());
      const matchesFilter =
        filter === 'all' ||
        (filter === 'processed' && record.status === 'Processed') ||
        (filter === 'high' && record.confidence >= 90);
      return matchesQuery && matchesFilter;
    });
  }, [records, query, filter]);

  const handleDelete = async (id) => {
    await deleteRecord(id);
    setRecords((current) => current.filter((record) => record.id !== id));
    app.notify('Record deleted from mock history.');
  };

  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-semibold text-primary">History</p>
        <h1 className="mt-1 text-3xl font-black tracking-tight">Previous uploads</h1>
      </section>
      <SearchBar value={query} onChange={setQuery} filter={filter} onFilterChange={setFilter} />

      <section className="glass-card overflow-hidden rounded-lg">
        {loading ? (
          <div className="p-5">
            <LoadingSpinner label="Loading saved records" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-400">
                <tr>
                  <th className="px-5 py-4">Record</th>
                  <th className="px-5 py-4">Extracted name</th>
                  <th className="px-5 py-4">Uploaded</th>
                  <th className="px-5 py-4">Confidence</th>
                  <th className="px-5 py-4">Status</th>
                  <th className="px-5 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {filteredRecords.map((record) => (
                  <tr key={record.id} className="bg-white/55 dark:bg-slate-950/30">
                    <td className="px-5 py-4">
                      <p className="font-bold">{record.fileName}</p>
                      <p className="text-xs text-slate-500">{record.id}</p>
                    </td>
                    <td className="px-5 py-4">{record.data.name}</td>
                    <td className="px-5 py-4 text-slate-500 dark:text-slate-400">
                      {record.uploadedAt}
                    </td>
                    <td className="px-5 py-4">
                      <span className="rounded-full bg-blue-50 px-2.5 py-1 text-xs font-bold text-primary dark:bg-blue-950/40 dark:text-blue-200">
                        {record.confidence}%
                      </span>
                    </td>
                    <td className="px-5 py-4">{record.status}</td>
                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          className="icon-btn"
                          type="button"
                          title="View"
                          aria-label={`View ${record.fileName}`}
                          onClick={() => {
                            app.setLatestResult({
                              ...record,
                              ocrText: 'Mock OCR text restored from history.',
                              previewUrl: '',
                            });
                            navigate('/results');
                          }}
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                        <button
                          className="icon-btn hover:border-rose-300 hover:text-rose-600"
                          type="button"
                          title="Delete"
                          aria-label={`Delete ${record.fileName}`}
                          onClick={() => handleDelete(record.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!filteredRecords.length && (
              <p className="p-6 text-center text-sm text-slate-500">No matching records found.</p>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
