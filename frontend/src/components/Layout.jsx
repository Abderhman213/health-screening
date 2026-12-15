import { ClipboardCheck, Info, History, Languages, LayoutDashboard, LogOut, Settings, ShieldPlus, Stethoscope } from 'lucide-react'
import { Link, NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth'
import { useI18n } from '../i18n'

export default function Layout() {
  const { t, toggle } = useI18n()
  const { user, logout } = useAuth()
  const link = ({ isActive }) =>
    `inline-flex items-center gap-2 h-control-sm px-3 rounded-sm text-label ${isActive ? 'bg-primary-50 text-primary-700 font-medium' : 'text-ink-2 hover:bg-subtle'}`
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-surface border-b border-border">
        <div className="max-w-page mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2 text-primary-600 font-bold text-h2">
            <ShieldPlus size={24} /> {t('app.name')}
          </Link>
          <nav className="flex items-center gap-1">
            <NavLink to="/about" className={link}><Info size={16} /><span className="hidden sm:inline">{t('nav.about')}</span></NavLink>
            {!user && <NavLink to="/login" className={link}>{t('auth.login')}</NavLink>}
            {user && <NavLink to="/screening" className={link}><Stethoscope size={16} /><span className="hidden sm:inline">{t('nav.newScreening')}</span></NavLink>}
            {user && <NavLink to="/history" className={link}><History size={16} /><span className="hidden sm:inline">{t('nav.history')}</span></NavLink>}
            {['staff', 'admin'].includes(user?.role) && <NavLink to="/staff" className={link}><ClipboardCheck size={16} /><span className="hidden md:inline">{t('nav.staff')}</span></NavLink>}
            {['staff', 'admin'].includes(user?.role) && <NavLink to="/dashboard" className={link}><LayoutDashboard size={16} /><span className="hidden md:inline">{t('nav.dashboard')}</span></NavLink>}
            {user?.role === 'admin' && <NavLink to="/admin" className={link}><Settings size={16} /><span className="hidden md:inline">{t('nav.admin')}</span></NavLink>}
            <button onClick={toggle} className="inline-flex items-center gap-2 h-control-sm px-3 rounded-sm text-label text-ink-2 hover:bg-subtle">
              <Languages size={16} />{t('nav.language')}
            </button>
            {user && <button onClick={logout} aria-label={t('nav.logout')} className="inline-flex items-center h-control-sm px-3 rounded-sm text-ink-2 hover:bg-subtle"><LogOut size={16} className="flip" /></button>}
          </nav>
        </div>
      </header>
      <main className="flex-1 w-full max-w-page mx-auto px-4 sm:px-6 py-8"><Outlet /></main>
    </div>
  )
}
