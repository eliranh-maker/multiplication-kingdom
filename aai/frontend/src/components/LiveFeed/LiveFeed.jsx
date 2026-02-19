import { useState, useEffect } from 'react'
import { useOutletContext } from 'react-router-dom'
import { MessageSquare, Clock, User } from 'lucide-react'
import api from '../../services/api'
import clsx from 'clsx'

const sentimentColors = {
  positive: 'bg-green-500',
  neutral: 'bg-gray-400',
  negative: 'bg-red-500',
  urgent: 'bg-orange-500',
}

const sentimentLabels = {
  positive: 'חיובי',
  neutral: 'ניטרלי',
  negative: 'שלילי',
  urgent: 'דחוף',
}

const statusLabels = {
  active: 'פעיל',
  closed: 'סגור',
  analyzed: 'נותח',
}

export default function LiveFeed() {
  const { wsEvents } = useOutletContext()
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState({ status: '', sentiment: '', category: '' })
  const [selectedConv, setSelectedConv] = useState(null)
  const [convDetail, setConvDetail] = useState(null)

  useEffect(() => {
    loadConversations()
  }, [filter])

  // Refresh on new WebSocket events
  useEffect(() => {
    if (wsEvents.length > 0 && wsEvents[0]?.event === 'new_message') {
      loadConversations()
    }
  }, [wsEvents])

  const loadConversations = async () => {
    try {
      const params = { page: 1, page_size: 50 }
      if (filter.status) params.status = filter.status
      if (filter.sentiment) params.sentiment = filter.sentiment
      if (filter.category) params.category = filter.category
      const { data } = await api.get('/conversations', { params })
      setConversations(data.items)
    } catch (e) {
      console.error('Failed to load conversations:', e)
    } finally {
      setLoading(false)
    }
  }

  const openConversation = async (conv) => {
    setSelectedConv(conv.id)
    try {
      const { data } = await api.get(`/conversations/${conv.id}`)
      setConvDetail(data)
    } catch (e) {
      console.error('Failed to load conversation detail:', e)
    }
  }

  const formatTime = (ts) => {
    const d = new Date(ts)
    return d.toLocaleString('he-IL', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' })
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64 text-gray-500">טוען...</div>
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold">פיד חי</h2>
        <div className="flex gap-2">
          <select
            value={filter.status}
            onChange={(e) => setFilter({ ...filter, status: e.target.value })}
            className="text-sm border border-gray-200 dark:border-gray-600 rounded-lg px-3 py-1.5 bg-white dark:bg-gray-700"
          >
            <option value="">כל הסטטוסים</option>
            <option value="active">פעיל</option>
            <option value="closed">סגור</option>
            <option value="analyzed">נותח</option>
          </select>
          <select
            value={filter.sentiment}
            onChange={(e) => setFilter({ ...filter, sentiment: e.target.value })}
            className="text-sm border border-gray-200 dark:border-gray-600 rounded-lg px-3 py-1.5 bg-white dark:bg-gray-700"
          >
            <option value="">כל הסנטימנטים</option>
            <option value="positive">חיובי</option>
            <option value="neutral">ניטרלי</option>
            <option value="negative">שלילי</option>
            <option value="urgent">דחוף</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Conversation list */}
        <div className="lg:col-span-1 space-y-2 max-h-[calc(100vh-12rem)] overflow-y-auto">
          {conversations.map((conv) => (
            <button
              key={conv.id}
              onClick={() => openConversation(conv)}
              className={clsx(
                'card w-full text-right transition-all hover:shadow-md cursor-pointer',
                selectedConv === conv.id && 'ring-2 ring-primary-500'
              )}
            >
              <div className="flex items-start justify-between mb-2">
                <span className={clsx('badge', {
                  'badge-positive': conv.sentiment === 'positive',
                  'badge-neutral': !conv.sentiment || conv.sentiment === 'neutral',
                  'badge-negative': conv.sentiment === 'negative',
                  'badge-urgent': conv.sentiment === 'urgent',
                })}>
                  {conv.sentiment ? sentimentLabels[conv.sentiment] : statusLabels[conv.status]}
                </span>
                <div className="flex items-center gap-1.5">
                  <span className={clsx('w-2 h-2 rounded-full', sentimentColors[conv.sentiment] || 'bg-gray-400')} />
                  <span className="font-medium text-sm">{conv.client_name || conv.client_phone}</span>
                </div>
              </div>
              {conv.summary && (
                <p className="text-xs text-gray-600 dark:text-gray-400 line-clamp-2 mb-2">{conv.summary}</p>
              )}
              <div className="flex items-center justify-between text-xs text-gray-400">
                <span className="flex items-center gap-1">
                  <MessageSquare size={12} />
                  {conv.message_count}
                </span>
                <span className="flex items-center gap-1">
                  <Clock size={12} />
                  {formatTime(conv.last_message_at)}
                </span>
              </div>
              {conv.category && (
                <span className="inline-block mt-2 text-xs bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-300 px-2 py-0.5 rounded">
                  {conv.category}
                </span>
              )}
            </button>
          ))}
          {conversations.length === 0 && (
            <div className="text-center text-gray-500 py-12">אין שיחות להצגה</div>
          )}
        </div>

        {/* Conversation detail */}
        <div className="lg:col-span-2 card">
          {convDetail ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-gray-200 dark:border-gray-700 pb-3">
                <div>
                  {convDetail.sentiment && (
                    <span className={clsx('badge', {
                      'badge-positive': convDetail.sentiment === 'positive',
                      'badge-neutral': convDetail.sentiment === 'neutral',
                      'badge-negative': convDetail.sentiment === 'negative',
                      'badge-urgent': convDetail.sentiment === 'urgent',
                    })}>
                      {sentimentLabels[convDetail.sentiment]}
                    </span>
                  )}
                </div>
                <div className="text-right">
                  <h3 className="font-bold">{convDetail.client_name || convDetail.client_phone}</h3>
                  <p className="text-xs text-gray-500">{convDetail.client_phone}</p>
                </div>
              </div>
              {convDetail.summary && (
                <div className="bg-blue-50 dark:bg-blue-900/20 p-3 rounded-lg">
                  <p className="text-sm font-medium text-blue-700 dark:text-blue-300 mb-1">סיכום AI</p>
                  <p className="text-sm text-blue-600 dark:text-blue-200">{convDetail.summary}</p>
                </div>
              )}
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {convDetail.messages?.map((msg) => (
                  <div
                    key={msg.id}
                    className={clsx('max-w-[80%] p-3 rounded-xl text-sm', {
                      'mr-auto bg-gray-100 dark:bg-gray-700': msg.direction === 'inbound',
                      'ml-auto bg-primary-100 dark:bg-primary-900/30': msg.direction === 'outbound',
                    })}
                  >
                    <p>{msg.body || msg.transcription || `[${msg.message_type}]`}</p>
                    <p className="text-xs text-gray-400 mt-1">{formatTime(msg.timestamp)}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              <div className="text-center">
                <MessageSquare size={48} className="mx-auto mb-2 opacity-30" />
                <p>בחר שיחה לצפייה</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
