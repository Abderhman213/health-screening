import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router'
import { api } from '../api'
import { useAuth } from '../auth'
import { Button, Card, ErrorText, Label, OptionCards, TextInput } from '../components/ui'
import { useI18n } from '../i18n'

export function Login() {
  const { t } = useI18n()
  const { login, user } = useAuth()
  const nav = useNavigate()
  const [f, setF] = useState({ email: '', password: '' })
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  if (user) return <Navigate to="/screening" replace />
  const submit = async (e) => {
    e.preventDefault(); setErr(''); setBusy(true)
    try { await login(f.email, f.password); nav('/screening') }
    catch (x) { setErr(x.status === 0 ? t('errors.network') : t('auth.wrong')) }
    setBusy(false)
  }
  return (
    <AuthShell title={t('auth.login')}>
      <form onSubmit={submit} className="flex flex-col gap-4">
        <div><Label htmlFor="email">{t('auth.email')}</Label>
          <TextInput id="email" type="email" dir="ltr" required value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></div>
        <div><Label htmlFor="pw">{t('auth.password')}</Label>
          <TextInput id="pw" type="password" dir="ltr" required value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} /></div>
        <ErrorText>{err}</ErrorText>
        <Button size="lg" loading={busy}>{t('auth.login')}</Button>
        <p className="text-label text-ink-2 text-center">{t('auth.noAccount')} <Link to="/register" className="text-primary-600 font-medium">{t('auth.register')}</Link></p>
      </form>
    </AuthShell>
  )
}

export function Register() {
  const { t } = useI18n()
  const { login, user } = useAuth()
  const nav = useNavigate()
  const [f, setF] = useState({ name: '', email: '', password: '', age: '', sex: null })
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  if (user) return <Navigate to="/screening" replace />
  const submit = async (e) => {
    e.preventDefault(); setErr(''); setBusy(true)
    try {
      await api('/auth/register', { method: 'POST', body: { ...f, age: f.age ? Number(f.age) : null } })
      await login(f.email, f.password); nav('/consent')
    } catch (x) {
      setErr(x.status === 409 ? t('auth.exists') : x.status === 0 ? t('errors.network') : t('errors.required'))
    }
    setBusy(false)
  }
  return (
    <AuthShell title={t('auth.register')}>
      <form onSubmit={submit} className="flex flex-col gap-4">
        <div><Label htmlFor="name">{t('auth.name')}</Label>
          <TextInput id="name" required minLength={2} value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></div>
        <div><Label htmlFor="email">{t('auth.email')}</Label>
          <TextInput id="email" type="email" dir="ltr" required value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></div>
        <div><Label htmlFor="pw">{t('auth.password')}</Label>
          <TextInput id="pw" type="password" dir="ltr" required minLength={8} placeholder={t('auth.passwordHint')} value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} /></div>
        <div><Label htmlFor="age">{t('auth.age')}</Label>
          <TextInput id="age" type="number" dir="ltr" min={18} max={100} value={f.age} onChange={(e) => setF({ ...f, age: e.target.value })} /></div>
        <div><Label>{t('auth.sex')}</Label>
          <OptionCards name="sex" value={f.sex} onChange={(v) => setF({ ...f, sex: v })}
            options={[{ value: 'male', label: t('opt.male') }, { value: 'female', label: t('opt.female') }]} /></div>
        <ErrorText>{err}</ErrorText>
        <Button size="lg" loading={busy}>{t('auth.register')}</Button>
        <p className="text-label text-ink-2 text-center">{t('auth.haveAccount')} <Link to="/login" className="text-primary-600 font-medium">{t('auth.login')}</Link></p>
      </form>
    </AuthShell>
  )
}

function AuthShell({ title, children }) {
  const { t } = useI18n()
  return (
    <div className="max-w-auth mx-auto">
      <p className="text-center text-ink-2 mb-6">{t('app.tagline')}</p>
      <Card className="p-6 sm:p-8 shadow-md">
        <h1 className="text-h1 font-bold mb-6">{title}</h1>
        {children}
      </Card>
    </div>
  )
}
