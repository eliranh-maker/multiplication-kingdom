import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './store/authStore'
import DashboardLayout from './components/Layout/DashboardLayout'
import Login from './components/Login'
import LiveFeed from './components/LiveFeed/LiveFeed'
import RiskRadar from './components/RiskRadar/RiskRadar'
import TaskManager from './components/TaskManager/TaskManager'
import ClientDirectory from './components/ClientDirectory/ClientDirectory'
import Analytics from './components/Analytics/Analytics'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-primary-600 mb-2">AAI</h1>
          <p className="text-gray-500">טוען...</p>
        </div>
      </div>
    )
  }
  return user ? children : <Navigate to="/login" replace />
}

function AdminRoute({ children }) {
  const { user } = useAuth()
  return user?.role === 'admin' ? children : <Navigate to="/" replace />
}

function AppRoutes() {
  const { user, loading } = useAuth()

  if (loading) return null

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <Login />} />
      <Route
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<LiveFeed />} />
        <Route path="/risk" element={<RiskRadar />} />
        <Route path="/tasks" element={<TaskManager />} />
        <Route path="/clients" element={<ClientDirectory />} />
        <Route
          path="/analytics"
          element={
            <AdminRoute>
              <Analytics />
            </AdminRoute>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  )
}
