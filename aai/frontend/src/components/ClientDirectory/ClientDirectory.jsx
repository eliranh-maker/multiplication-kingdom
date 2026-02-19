import { useState, useEffect } from 'react'
import { Users, Search, Phone, Building2, AlertTriangle } from 'lucide-react'
import api from '../../services/api'
import clsx from 'clsx'

export default function ClientDirectory() {
  const [clients, setClients] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [selectedClient, setSelectedClient] = useState(null)
  const [clientDetail, setClientDetail] = useState(null)

  useEffect(() => {
    loadClients()
  }, [page, search])

  const loadClients = async () => {
    try {
      const params = { page, page_size: 50 }
      if (search) params.search = search
      const { data } = await api.get('/clients', { params })
      setClients(data.items)
      setTotal(data.total)
    } catch (e) {
      console.error('Failed to load clients:', e)
    } finally {
      setLoading(false)
    }
  }

  const openClient = async (clientId) => {
    setSelectedClient(clientId)
    try {
      const { data } = await api.get(`/clients/${clientId}`)
      setClientDetail(data)
    } catch (e) {
      console.error('Failed to load client:', e)
    }
  }

  const formatDate = (ts) => {
    if (!ts) return 'לא ידוע'
    return new Date(ts).toLocaleDateString('he-IL', { day: '2-digit', month: '2-digit', year: 'numeric' })
  }

  const getRiskColor = (score) => {
    if (score >= 70) return 'text-red-500'
    if (score >= 40) return 'text-orange-500'
    return 'text-green-500'
  }

  const totalPages = Math.ceil(total / 50)

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Users className="text-primary-600" size={24} />
          <h2 className="text-xl font-bold">מאגר לקוחות</h2>
          <span className="text-sm text-gray-500">{total} לקוחות</span>
        </div>
      </div>

      {/* Search */}
      <div className="relative max-w-md">
        <Search className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
        <input
          type="text"
          placeholder="חיפוש לפי שם, טלפון או חברה..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          className="w-full pr-10 pl-4 py-2 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Client list */}
        <div className="lg:col-span-1 space-y-2 max-h-[calc(100vh-14rem)] overflow-y-auto">
          {loading ? (
            <div className="text-center text-gray-500 py-12">טוען...</div>
          ) : (
            clients.map((client) => (
              <button
                key={client.id}
                onClick={() => openClient(client.id)}
                className={clsx(
                  'card w-full text-right hover:shadow-md transition-all cursor-pointer',
                  selectedClient === client.id && 'ring-2 ring-primary-500'
                )}
              >
                <div className="flex items-start justify-between">
                  <span className={clsx('text-lg font-bold', getRiskColor(client.risk_score))}>
                    {client.risk_score}
                  </span>
                  <div className="text-right">
                    <h3 className="font-medium text-sm">{client.display_name || client.phone_number}</h3>
                    {client.company_name && (
                      <p className="text-xs text-gray-500 flex items-center gap-1 justify-end">
                        <Building2 size={10} />
                        {client.company_name}
                      </p>
                    )}
                  </div>
                </div>
                <div className="flex items-center justify-between mt-2 text-xs text-gray-400">
                  <span>קשר אחרון: {formatDate(client.last_contact_at)}</span>
                  <span className="flex items-center gap-1">
                    <Phone size={10} />
                    {client.phone_number}
                  </span>
                </div>
              </button>
            ))
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 pt-4">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                className="btn-secondary text-xs px-3 py-1 disabled:opacity-50"
              >
                הקודם
              </button>
              <span className="text-sm text-gray-500">{page} / {totalPages}</span>
              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page === totalPages}
                className="btn-secondary text-xs px-3 py-1 disabled:opacity-50"
              >
                הבא
              </button>
            </div>
          )}
        </div>

        {/* Client detail */}
        <div className="lg:col-span-2 card">
          {clientDetail ? (
            <div className="space-y-6">
              <div className="flex items-start justify-between border-b border-gray-200 dark:border-gray-700 pb-4">
                <div className="flex items-center gap-2">
                  <span className={clsx('text-2xl font-bold', getRiskColor(clientDetail.risk_score))}>
                    {clientDetail.risk_score}
                  </span>
                  <span className="text-xs text-gray-500">ציון סיכון</span>
                </div>
                <div className="text-right">
                  <h3 className="text-lg font-bold">{clientDetail.display_name || clientDetail.phone_number}</h3>
                  {clientDetail.company_name && (
                    <p className="text-sm text-gray-500">{clientDetail.company_name}</p>
                  )}
                  <p className="text-sm text-gray-400">{clientDetail.phone_number}</p>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div className="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-4 text-center">
                  <p className="text-2xl font-bold text-primary-600">{clientDetail.total_conversations}</p>
                  <p className="text-xs text-gray-500 mt-1">שיחות</p>
                </div>
                <div className="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-4 text-center">
                  <p className="text-2xl font-bold text-orange-500">{clientDetail.open_tasks_count}</p>
                  <p className="text-xs text-gray-500 mt-1">משימות פתוחות</p>
                </div>
                <div className="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-4 text-center">
                  <p className="text-2xl font-bold">{formatDate(clientDetail.last_contact_at)}</p>
                  <p className="text-xs text-gray-500 mt-1">קשר אחרון</p>
                </div>
              </div>

              <div>
                <p className="text-xs text-gray-500 mb-1">תאריך הצטרפות</p>
                <p className="text-sm">{formatDate(clientDetail.created_at)}</p>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              <div className="text-center">
                <Users size={48} className="mx-auto mb-2 opacity-30" />
                <p>בחר לקוח לצפייה בפרופיל</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
