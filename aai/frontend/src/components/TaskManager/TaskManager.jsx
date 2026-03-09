import { useState, useEffect } from 'react'
import { CheckSquare, Clock, User, AlertCircle } from 'lucide-react'
import api from '../../services/api'
import clsx from 'clsx'

const columns = [
  { key: 'open', label: 'פתוח', color: 'border-t-blue-500' },
  { key: 'in_progress', label: 'בטיפול', color: 'border-t-yellow-500' },
  { key: 'done', label: 'הושלם', color: 'border-t-green-500' },
]

const priorityConfig = {
  urgent: { label: 'דחוף', className: 'badge-urgent' },
  high: { label: 'גבוה', className: 'badge-negative' },
  medium: { label: 'בינוני', className: 'badge-neutral' },
  low: { label: 'נמוך', className: 'badge-positive' },
}

export default function TaskManager() {
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [filterUser, setFilterUser] = useState('')
  const [filterCategory, setFilterCategory] = useState('')

  useEffect(() => {
    loadTasks()
  }, [filterUser, filterCategory])

  const loadTasks = async () => {
    try {
      const params = {}
      if (filterUser) params.assigned_user_id = filterUser
      if (filterCategory) params.category = filterCategory
      const { data } = await api.get('/tasks', { params })
      setTasks(data)
    } catch (e) {
      console.error('Failed to load tasks:', e)
    } finally {
      setLoading(false)
    }
  }

  const updateTaskStatus = async (taskId, newStatus) => {
    try {
      await api.patch(`/tasks/${taskId}`, { status: newStatus })
      loadTasks()
    } catch (e) {
      console.error('Failed to update task:', e)
    }
  }

  const getColumnTasks = (status) => tasks.filter((t) => t.status === status)

  const formatDate = (dateStr) => {
    if (!dateStr) return null
    const d = new Date(dateStr)
    return d.toLocaleDateString('he-IL', { day: '2-digit', month: '2-digit' })
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64 text-gray-500">טוען...</div>
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <CheckSquare className="text-primary-600" size={24} />
          <h2 className="text-xl font-bold">ניהול משימות</h2>
          <span className="text-sm text-gray-500">{tasks.length} משימות</span>
        </div>
        <div className="flex gap-2">
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="text-sm border border-gray-200 dark:border-gray-600 rounded-lg px-3 py-1.5 bg-white dark:bg-gray-700"
          >
            <option value="">כל הקטגוריות</option>
            <option value="VAT">מע"מ</option>
            <option value="Salary">שכר</option>
            <option value="Annual Report">דו"ח שנתי</option>
            <option value="Tax Advance">מקדמות מס</option>
            <option value="Invoice">חשבונית</option>
          </select>
        </div>
      </div>

      {/* Kanban Board */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {columns.map((col) => (
          <div key={col.key} className={clsx('card border-t-4', col.color)}>
            <div className="flex items-center justify-between mb-4">
              <span className="bg-gray-100 dark:bg-gray-700 text-xs px-2 py-1 rounded-full">
                {getColumnTasks(col.key).length}
              </span>
              <h3 className="font-bold text-sm">{col.label}</h3>
            </div>

            <div className="space-y-3 max-h-[calc(100vh-16rem)] overflow-y-auto">
              {getColumnTasks(col.key).map((task) => (
                <div
                  key={task.id}
                  className="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-3 border border-gray-100 dark:border-gray-600"
                >
                  <div className="flex items-start justify-between mb-2">
                    <span className={clsx('badge text-xs', priorityConfig[task.priority]?.className)}>
                      {priorityConfig[task.priority]?.label}
                    </span>
                  </div>
                  <p className="text-sm font-medium mb-2">{task.title}</p>
                  <div className="flex items-center justify-between text-xs text-gray-400">
                    <div className="flex gap-2">
                      {col.key !== 'done' && col.key !== 'in_progress' && (
                        <button
                          onClick={() => updateTaskStatus(task.id, 'in_progress')}
                          className="text-blue-500 hover:text-blue-700"
                        >
                          התחל
                        </button>
                      )}
                      {col.key !== 'done' && (
                        <button
                          onClick={() => updateTaskStatus(task.id, 'done')}
                          className="text-green-500 hover:text-green-700"
                        >
                          סיים
                        </button>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {task.client_name && (
                        <span className="flex items-center gap-1">
                          <User size={10} />
                          {task.client_name}
                        </span>
                      )}
                      {task.due_date && (
                        <span className="flex items-center gap-1">
                          <Clock size={10} />
                          {formatDate(task.due_date)}
                        </span>
                      )}
                    </div>
                  </div>
                  {task.category && (
                    <span className="inline-block mt-2 text-xs bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-300 px-2 py-0.5 rounded">
                      {task.category}
                    </span>
                  )}
                </div>
              ))}
              {getColumnTasks(col.key).length === 0 && (
                <div className="text-center text-gray-400 text-xs py-8">
                  אין משימות
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
