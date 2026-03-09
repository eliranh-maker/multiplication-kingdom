import { useState, useEffect } from 'react'
import { AlertTriangle, Clock, MessageSquare, User } from 'lucide-react'
import api from '../../services/api'
import clsx from 'clsx'

export default function RiskRadar() {
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadRiskConversations()
  }, [])

  const loadRiskConversations = async () => {
    try {
      const { data } = await api.get('/conversations/risk')
      setConversations(data)
    } catch (e) {
      console.error('Failed to load risk conversations:', e)
    } finally {
      setLoading(false)
    }
  }

  const formatTime = (ts) => {
    const d = new Date(ts)
    const now = new Date()
    const diff = Math.floor((now - d) / (1000 * 60 * 60))
    if (diff < 1) return 'פחות משעה'
    if (diff < 24) return `לפני ${diff} שעות`
    return `לפני ${Math.floor(diff / 24)} ימים`
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64 text-gray-500">טוען...</div>
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3">
        <AlertTriangle className="text-red-500" size={24} />
        <h2 className="text-xl font-bold">מכ"ם סיכונים</h2>
        <span className="badge badge-negative">{conversations.length} פעילים</span>
      </div>

      {conversations.length === 0 ? (
        <div className="card text-center py-12">
          <AlertTriangle size={48} className="mx-auto mb-3 text-green-500 opacity-50" />
          <p className="text-gray-500 text-lg">אין התראות פעילות</p>
          <p className="text-gray-400 text-sm mt-1">כל הלקוחות במצב תקין</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {conversations.map((conv) => (
            <div
              key={conv.id}
              className={clsx('card border-r-4 transition-all hover:shadow-lg', {
                'border-r-red-500': conv.sentiment === 'urgent',
                'border-r-orange-500': conv.sentiment === 'negative',
              })}
            >
              <div className="flex items-start justify-between mb-3">
                <span className={clsx('badge', {
                  'badge-urgent': conv.sentiment === 'urgent',
                  'badge-negative': conv.sentiment === 'negative',
                })}>
                  {conv.sentiment === 'urgent' ? 'דחוף' : 'שלילי'}
                </span>
                <div className="text-right">
                  <h3 className="font-bold text-sm">{conv.client_name || conv.client_phone}</h3>
                  <p className="text-xs text-gray-500">{conv.client_phone}</p>
                </div>
              </div>

              {conv.summary && (
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-3 line-clamp-3">{conv.summary}</p>
              )}

              <div className="flex items-center justify-between text-xs text-gray-400 pt-2 border-t border-gray-100 dark:border-gray-700">
                <span className="flex items-center gap-1">
                  <MessageSquare size={12} />
                  {conv.message_count} הודעות
                </span>
                <span className="flex items-center gap-1">
                  <Clock size={12} />
                  {formatTime(conv.last_message_at)}
                </span>
              </div>

              {conv.category && (
                <span className="inline-block mt-2 text-xs bg-gray-100 dark:bg-gray-700 px-2 py-0.5 rounded">
                  {conv.category}
                </span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
