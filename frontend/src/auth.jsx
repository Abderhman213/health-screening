import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  // Kept in sessionStorage: the token is gone when the tab closes (shared lab machines).
  const [token, setToken] = useState(() => sessionStorage.getItem('token'))
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  const loadMe = useCallback(async (tk) => {
    if (!tk) { setUser(null); setReady(true); return }
    try { setUser(await api('/auth/me', { token: tk })) }
    catch { sessionStorage.removeItem('token'); setToken(null); setUser(null) }
    setReady(true)
  }, [])

  useEffect(() => { loadMe(token) }, [token, loadMe])

  const login = async (email, password) => {
    const res = await api('/auth/login', { method: 'POST', form: { username: email, password } })
    sessionStorage.setItem('token', res.access_token)
    setToken(res.access_token)
  }
  const logout = () => { sessionStorage.removeItem('token'); setToken(null); setUser(null) }
  const consent = async () => setUser(await api('/auth/consent', { method: 'POST', token }))

  return (
    <AuthContext.Provider value={{ token, user, ready, login, logout, consent }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
