import { NavLink } from 'react-router-dom'
import { useAuth } from '../../store/authStore'
import {
  MessageSquare,
  AlertTriangle,
  CheckSquare,
  Users,
  BarChart3,
  LogOut,
  Moon,
  Sun,
} from 'lucide-react'
import { useState, useEffect } from 'react'

const navItems = [
  { to: '/', icon: MessageSquare, label: 'פיד חי' },
  { to: '/risk', icon: AlertTriangle, label: 'מכ"ם סיכונים' },
  { to: '/tasks', icon: CheckSquare, label: 'משימות' },
  { to: '/clients', icon: Users, label: 'לקוחות' },
  { to: '/analytics', icon: BarChart3, label: 'אנליטיקה', adminOnly: true },
]

export default function Sidebar() {
  const { user, logout } = useAuth()
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])

  return (
    <aside className="fixed right-0 top-0 h-full w-64 bg-white dark:bg-gray-800 border-l border-gray-200 dark:border-gray-700 flex flex-col z-50">
      {/* Logo */}
      <div className="p-6 border-b border-gray-200 dark:border-gray-700">
        <h1 className="text-xl font-bold text-primary-600">AAI</h1>
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Accountant-AI Insights</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4">
        {navItems
          .filter((item) => !item.adminOnly || user?.role === 'admin')
          .map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-6 py-3 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-primary-50 dark:bg-primary-900/20 text-primary-700 dark:text-primary-300 border-l-3 border-primary-600'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700/50'
                }`
              }
            >
              <item.icon size={20} />
              <span>{item.label}</span>
            </NavLink>
          ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200 dark:border-gray-700 space-y-3">
        <button
          onClick={() => setDark(!dark)}
          className="flex items-center gap-2 w-full px-3 py-2 text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700/50 rounded-lg transition-colors"
        >
          {dark ? <Sun size={18} /> : <Moon size={18} />}
          <span>{dark ? 'מצב בהיר' : 'מצב כהה'}</span>
        </button>

        <div className="flex items-center gap-3 px-3">
          <div className="w-8 h-8 rounded-full bg-primary-100 dark:bg-primary-900 flex items-center justify-center text-primary-700 dark:text-primary-300 text-sm font-medium">
            {user?.full_name?.charAt(0)}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">{user?.full_name}</p>
            <p className="text-xs text-gray-500 truncate">{user?.role === 'admin' ? 'מנהל' : 'רואה חשבון'}</p>
          </div>
          <button onClick={logout} className="text-gray-400 hover:text-red-500 transition-colors">
            <LogOut size={18} />
          </button>
        </div>
      </div>
    </aside>
  )
}
