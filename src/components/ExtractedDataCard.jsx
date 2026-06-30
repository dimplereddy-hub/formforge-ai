import { AtSign, CalendarDays, Contact, MapPin, Phone, ShieldCheck } from 'lucide-react';

const fieldIcons = {
  name: Contact,
  phone: Phone,
  email: AtSign,
  address: MapPin,
  date: CalendarDays,
};

const labels = {
  name: 'Name',
  phone: 'Phone',
  email: 'Email',
  address: 'Address',
  date: 'Date',
};

export default function ExtractedDataCard({ data, confidence }) {
  const entries = Object.entries(data || {});

  return (
    <section className="glass-card rounded-lg p-5">
      <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-lg font-bold">Extracted fields</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            AI-normalized values from OCR text
          </p>
        </div>
        <div className="inline-flex items-center gap-2 rounded-lg bg-emerald-50 px-3 py-2 text-sm font-bold text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300">
          <ShieldCheck className="h-4 w-4" />
          {confidence}% confidence
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        {entries.map(([key, value]) => {
          const Icon = fieldIcons[key] || Contact;
          return (
            <div
              key={key}
              className="rounded-lg border border-slate-200 bg-white/70 p-4 dark:border-slate-700 dark:bg-slate-950/50"
            >
              <div className="mb-2 flex items-center gap-2 text-xs font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <Icon className="h-4 w-4 text-primary" />
                {labels[key] || key.replace(/([A-Z])/g, ' $1')}
              </div>
              <p className="break-words text-sm font-semibold text-slate-800 dark:text-slate-100">
                {value}
              </p>
            </div>
          );
        })}
      </div>
    </section>
  );
}
