import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import LoginPage          from './pages/LoginPage.jsx'
import ChangePasswordPage from './pages/ChangePasswordPage.jsx'
import DashboardPage      from './pages/DashboardPage.jsx'
import AssessmentPage     from './pages/AssessmentPage.jsx'
import ChatPage           from './pages/ChatPage.jsx'
import QuizPage           from './pages/QuizPage.jsx'
import ModulesPage        from './pages/ModulesPage.jsx'
import CertificatePage    from './pages/CertificatePage.jsx'
import UserManagement     from './pages/UserManagement.jsx'
import Layout             from './components/Layout.jsx'

const getUser = () => {
  try {
    return JSON.parse(localStorage.getItem('user') || '{}')
  } catch {
    return {}
  }
}
const isLoggedIn = () => !!localStorage.getItem('user')
const isAdmin    = () => getUser().role === 'admin'
const mustChangePassword = () => getUser().must_change_password === true

function PrivateRoute({ children }) {
  if (!isLoggedIn()) return <Navigate to="/login" replace />
  const user = getUser()
  if (user.must_change_password && window.location.pathname !== '/change-password') {
    return <Navigate to="/change-password" replace />
  }
  return children
}

function AdminRoute({ children }) {
  if (!isLoggedIn()) return <Navigate to="/login" replace />
  if (!isAdmin())    return <Navigate to="/dashboard" replace />
  return children
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* ── Public ── */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/change-password" element={
          isLoggedIn() ? <ChangePasswordPage /> : <Navigate to="/login" replace />
        } />

        {/* ── Protected (Layout wraps all) ── */}
        <Route path="/" element={<PrivateRoute><Layout /></PrivateRoute>}>
          <Route index element={<Navigate to={isAdmin() ? '/admin/users' : '/dashboard'} replace />} />

          {/* Employee pages */}
          <Route path="dashboard"           element={<DashboardPage />} />
          <Route path="assessment"          element={<AssessmentPage />} />
          <Route path="modules"             element={<ModulesPage />} />
          <Route path="chat"                element={<ChatPage />} />
          <Route path="quiz/:moduleId"      element={<QuizPage />} />
          <Route path="certificate"         element={<CertificatePage />} />

          {/* Admin pages */}
          <Route path="admin/users"      element={<AdminRoute><UserManagement /></AdminRoute>} />
          <Route path="admin/employees"  element={<AdminRoute><UserManagement /></AdminRoute>} />
          <Route path="admin/audit"      element={<AdminRoute><UserManagement /></AdminRoute>} />
          <Route path="admin/settings"   element={<AdminRoute><UserManagement /></AdminRoute>} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
