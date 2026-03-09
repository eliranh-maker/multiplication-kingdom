import { Outlet } from 'react-router-dom'
import { useState, useCallback } from 'react'
import Sidebar from './Sidebar'
import TopBar from './TopBar'
import { useWebSocket } from '../../hooks/useWebSocket'

export default function DashboardLayout() {
  const [searchQuery, setSearchQuery] = useState('')
  const [wsEvents, setWsEvents] = useState([])

  const handleWsMessage = useCallback((data) => {
    setWsEvents((prev) => [data, ...prev].slice(0, 100))
  }, [])

  const { connected } = useWebSocket(handleWsMessage)

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <Sidebar />
      <div className="mr-64">
        <TopBar
          connected={connected}
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
        />
        <main className="p-6">
          <Outlet context={{ searchQuery, wsEvents }} />
        </main>
      </div>
    </div>
  )
}
