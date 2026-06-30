import { NavLink } from 'react-router-dom';
import { FileScan, History, Home, Moon, Settings, Sun } from 'lucide-react';

const navItems = [
  { to: '/', label: 'Home', icon: Home },
  { to: '/history', label: 'History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Navbar({ darkMode, setDarkMode }) {
  return (
    <header className="sticky top-0 z-40 border-b border-white/60 bg-white/72 backdrop-blur-xl dark:border-slate-800/80 dark:bg-slate-950/72">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <NavLink to="/" className="flex items-center gap-3" aria-label="FormForge AI Home">
          <span className="grid h-10 w-10 place-items-center rounded-lg bg-gradient-to-br from-primary to-secondary text-white shadow-lg shadow-blue-600/20">
            <FileScan className="h-5 w-5" />
          </span>
          <span>
            <span className="block text-base font-bold tracking-tight">FormForge AI</span>
            <span className="hidden text-xs text-slate-500 dark:text-slate-400 sm:block">
              Offline OCR workspace
            </span>
          </span>
        </NavLink>

        <div className="flex items-center gap-2">
          <div className="hidden items-center gap-1 rounded-lg border border-slate-200 bg-white/80 p-1 dark:border-slate-700 dark:bg-slate-900/80 md:flex">
            {navItems.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `inline-flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? 'bg-primary text-white shadow-sm'
                      : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {label}
              </NavLink>
            ))}
          </div>
          <button
            className="icon-btn"
            type="button"
            aria-label="Toggle dark mode"
            title="Toggle theme"
            onClick={() => setDarkMode((current) => !current)}
          >
            {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>
        </div>
      </nav>

      <div className="grid grid-cols-3 border-t border-slate-200 bg-white/90 dark:border-slate-800 dark:bg-slate-950/90 md:hidden">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center justify-center gap-2 px-3 py-3 text-sm font-medium ${
                isActive ? 'text-primary dark:text-blue-300' : 'text-slate-500 dark:text-slate-400'
              }`
            }
          >
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
      </div>
    </header>
  );
}
