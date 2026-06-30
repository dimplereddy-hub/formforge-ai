import { useState } from 'react';
import { Info, MonitorCog, Moon, Sun, Wifi, WifiOff } from 'lucide-react';

function ToggleRow({ icon: Icon, title, description, checked, onChange }) {
  return (
    <div className="flex items-center justify-between gap-4 rounded-lg border border-slate-200 bg-white/70 p-4 dark:border-slate-700 dark:bg-slate-950/50">
      <div className="flex items-center gap-3">
        <span className="grid h-10 w-10 place-items-center rounded-lg bg-blue-50 text-primary dark:bg-blue-950/40 dark:text-blue-200">
          <Icon className="h-5 w-5" />
        </span>
        <span>
          <span className="block text-sm font-bold">{title}</span>
          <span className="text-sm text-slate-500 dark:text-slate-400">{description}</span>
        </span>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        className={`relative h-7 w-12 rounded-full transition ${
          checked ? 'bg-primary' : 'bg-slate-300 dark:bg-slate-700'
        }`}
        onClick={() => onChange(!checked)}
      >
        <span
          className={`absolute top-1 h-5 w-5 rounded-full bg-white transition ${
            checked ? 'left-6' : 'left-1'
          }`}
        />
      </button>
    </div>
  );
}

export default function Settings({ app }) {
  const [offlineMode, setOfflineMode] = useState(true);
  const [onlineMode, setOnlineMode] = useState(false);

  const updateOfflineMode = (value) => {
    setOfflineMode(value);
    app.notify(value ? 'Offline mode enabled.' : 'Offline mode disabled.');
  };

  const updateOnlineMode = (value) => {
    setOnlineMode(value);
    app.notify(value ? 'Online mode enabled for mock sync.' : 'Online mode disabled.');
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <p className="text-sm font-semibold text-primary">Settings</p>
        <h1 className="text-3xl font-black tracking-tight">Workspace preferences</h1>
        <p className="max-w-xl text-sm leading-6 text-slate-500 dark:text-slate-400">
          Control the local dashboard experience while the backend OCR and AI pipeline is being
          built.
        </p>
      </section>

      <section className="glass-card space-y-4 rounded-lg p-5">
        <ToggleRow
          icon={app.darkMode ? Moon : Sun}
          title="Dark / Light mode"
          description="Switch the visual theme across the dashboard."
          checked={app.darkMode}
          onChange={app.setDarkMode}
        />
        <ToggleRow
          icon={WifiOff}
          title="Offline mode"
          description="Prioritize local CPU inference and local storage."
          checked={offlineMode}
          onChange={updateOfflineMode}
        />
        <ToggleRow
          icon={Wifi}
          title="Online mode"
          description="Placeholder for optional sync when the backend is ready."
          checked={onlineMode}
          onChange={updateOnlineMode}
        />
        <div className="rounded-lg border border-slate-200 bg-white/70 p-5 dark:border-slate-700 dark:bg-slate-950/50">
          <div className="mb-3 flex items-center gap-2">
            <Info className="h-5 w-5 text-secondary" />
            <h2 className="font-bold">About FormForge AI</h2>
          </div>
          <p className="text-sm leading-6 text-slate-600 dark:text-slate-300">
            FormForge AI converts handwritten and printed forms into structured JSON using OCR and
            local AI models. This frontend uses mocked Axios responses only and is ready to connect
            to FastAPI endpoints.
          </p>
          <div className="mt-4 flex flex-wrap gap-2">
            {['React', 'Vite', 'Tailwind CSS', 'Axios', 'React Router', 'Lucide Icons'].map(
              (item) => (
                <span
                  key={item}
                  className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                >
                  {item}
                </span>
              )
            )}
          </div>
        </div>
        <div className="rounded-lg bg-gradient-to-br from-primary to-secondary p-5 text-white">
          <MonitorCog className="mb-3 h-6 w-6" />
          <p className="text-lg font-bold">Backend connection point</p>
          <p className="mt-2 text-sm leading-6 text-white/85">
            Replace the mock functions in services/api.js with real upload, extract, history, and
            delete routes when the FastAPI service is available.
          </p>
        </div>
      </section>
    </div>
  );
}
