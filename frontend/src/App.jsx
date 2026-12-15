import { Navigate, Route, Routes } from 'react-router'
import { useAuth } from './auth'
import Layout from './components/Layout'
import { Login, Register } from './pages/Auth'
import About from './pages/About'
import Admin from './pages/Admin'
import Consent from './pages/Consent'
import Dashboard from './pages/Dashboard'
import History from './pages/History'
import Result from './pages/Result'
import Screening from './pages/Screening'
import Staff from './pages/Staff'

function Private({ children, roles }) {
  const { user, ready } = useAuth()
  if (!ready) return null
  if (!user) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<About />} />
        <Route path="about" element={<About />} />
        <Route path="login" element={<Login />} />
        <Route path="register" element={<Register />} />
        <Route path="consent" element={<Private><Consent /></Private>} />
        <Route path="screening" element={<Private><Screening /></Private>} />
        <Route path="results/:id" element={<Private><Result /></Private>} />
        <Route path="history" element={<Private><History /></Private>} />
        <Route path="staff" element={<Private roles={['staff', 'admin']}><Staff /></Private>} />
        <Route path="dashboard" element={<Private roles={['staff', 'admin']}><Dashboard /></Private>} />
        <Route path="admin" element={<Private roles={['admin']}><Admin /></Private>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
