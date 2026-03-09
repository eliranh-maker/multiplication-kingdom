import { useState, useEffect } from 'react'
import { BarChart3, TrendingUp, Users, AlertTriangle, CheckSquare, MessageSquare } from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  PieChart, Pie, Cell, ResponsiveContainer, LineChart, Line,
} from 'recharts'
import api from '../../services/api'

const COLORS = ['#22c55e', '#6b7280', '#ef4444', '#f59e0b']
const SENTIMENT_LABELS = { positive: 'חיובי', neutral: 'ניטרלי', negative: 'שלילי', urgent: 'דחוף' }

export default function Analytics() {
  const [overview, setOverview] = useState(null)
  const [workload, setWorkload] = useState([])
  const [trends, setTrends] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/analytics/overview'),
      api.get('/analytics/workload'),
      api.get('/analytics/trends?days=30'),
    ])
      .then(([overviewRes, workloadRes, trendsRes]) => {
        setOverview(overviewRes.data)
        setWorkload(workloadRes.data)
        setTrends(trendsRes.data)
      })
      .catch((e) => console.error('Failed to load analytics:', e))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="flex items-center justify-center h-64 text-gray-500">טוען...</div>
  }

  if (!overview) return null

  const sentimentData = Object.entries(overview.sentiment_distribution).map(([key, value]) => ({
    name: SENTIMENT_LABELS[key] || key,
    value,
  }))

  const categoryData = Object.entries(overview.category_distribution).map(([key, value]) => ({
    name: key,
    count: value,
  }))

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <BarChart3 className="text-primary-600" size={24} />
        <h2 className="text-xl font-bold">אנליטיקה</h2>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-4">
        <KPICard icon={MessageSquare} label="שיחות היום" value={overview.total_conversations_today} color="text-primary-600" />
        <KPICard icon={MessageSquare} label="שיחות השבוע" value={overview.total_conversations_week} color="text-blue-500" />
        <KPICard icon={MessageSquare} label="שיחות החודש" value={overview.total_conversations_month} color="text-indigo-500" />
        <KPICard icon={CheckSquare} label="משימות פתוחות" value={overview.total_open_tasks} color="text-orange-500" />
        <KPICard icon={Users} label={'סה"כ לקוחות'} value={overview.total_clients} color="text-green-500" />
        <KPICard icon={AlertTriangle} label="לקוחות בסיכון" value={overview.clients_at_risk} color="text-red-500" />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Sentiment Distribution */}
        <div className="card">
          <h3 className="font-bold text-sm mb-4">התפלגות סנטימנט (30 יום)</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={sentimentData}
                cx="50%"
                cy="50%"
                labelLine={false}
                outerRadius={90}
                dataKey="value"
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              >
                {sentimentData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Category Distribution */}
        <div className="card">
          <h3 className="font-bold text-sm mb-4">התפלגות קטגוריות (30 יום)</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={categoryData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Trends */}
      <div className="card">
        <h3 className="font-bold text-sm mb-4">מגמות שיחות (30 יום)</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={trends}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" tick={{ fontSize: 11 }} />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="conversations" stroke="#3b82f6" name="שיחות" strokeWidth={2} />
            <Line type="monotone" dataKey="negative_sentiment" stroke="#ef4444" name="שלילי/דחוף" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Employee Workload */}
      <div className="card">
        <h3 className="font-bold text-sm mb-4">עומס עבודה לפי עובד</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-700">
                <th className="py-2 text-right font-medium text-gray-500">עובד</th>
                <th className="py-2 text-center font-medium text-gray-500">לקוחות</th>
                <th className="py-2 text-center font-medium text-gray-500">משימות פתוחות</th>
                <th className="py-2 text-center font-medium text-gray-500">בטיפול</th>
                <th className="py-2 text-center font-medium text-gray-500">הושלמו (שבוע)</th>
              </tr>
            </thead>
            <tbody>
              {workload.map((w) => (
                <tr key={w.user_id} className="border-b border-gray-100 dark:border-gray-700/50">
                  <td className="py-3 font-medium">{w.user_name}</td>
                  <td className="py-3 text-center">{w.assigned_clients}</td>
                  <td className="py-3 text-center">
                    <span className="bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 px-2 py-0.5 rounded text-xs">
                      {w.open_tasks}
                    </span>
                  </td>
                  <td className="py-3 text-center">
                    <span className="bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300 px-2 py-0.5 rounded text-xs">
                      {w.in_progress_tasks}
                    </span>
                  </td>
                  <td className="py-3 text-center">
                    <span className="bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300 px-2 py-0.5 rounded text-xs">
                      {w.completed_tasks_week}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function KPICard({ icon: Icon, label, value, color }) {
  return (
    <div className="card flex flex-col items-center text-center">
      <Icon size={20} className={color} />
      <p className="text-2xl font-bold mt-2">{value}</p>
      <p className="text-xs text-gray-500 mt-1">{label}</p>
    </div>
  )
}
