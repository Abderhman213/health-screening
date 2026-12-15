import { Navigate, Route, Routes } from 'react-router'
import { useAuth } from './auth'
import Layout from './components/Layout'
import { Login, Register } from './pages/Auth'
import Consent from './pages/Consent'
import History from './pages/History'
import Result from './pages/Result'
import Screening from './pages/Screening'

function Private({ children }) {
  const { user, ready } = useAuth()
  if (!ready) return null
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Navigate to="/screening" replace />} />
        <Route path="login" element={<Login />} />
        <Route path="register" element={<Register />} />
        <Route path="consent" element={<Private><Consent /></Private>} />
        <Route path="screening" element={<Private><Screening /></Private>} />
        <Route path="results/:id" element={<Private><Result /></Private>} />
        <Route path="history" element={<Private><History /></Private>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
