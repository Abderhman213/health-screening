import { ShieldCheck } from 'lucide-react'
import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router'
import { useAuth } from '../auth'
import { Button, Card } from '../components/ui'
import { useI18n } from '../i18n'

export default function Consent() {
  const { t } = useI18n()
  const { user, consent } = useAuth()
  const nav = useNavigate()
  const [busy, setBusy] = useState(false)
  if (user?.consented_at) return <Navigate to="/screening" replace />
  const agree = async () => { setBusy(true); await consent(); nav('/screening') }
  return (
    <div className="max-w-wizard mx-auto">
      <Card className="p-6 sm:p-8 shadow-md flex flex-col gap-6">
        <ShieldCheck size={40} className="text-primary-600" strokeWidth={1.75} />
        <h1 className="text-h1 font-bold">{t('consent.title')}</h1>
        <p className="text-body text-ink-2">{t('consent.body')}</p>
        <Button size="lg" loading={busy} onClick={agree}>{t('consent.agree')}</Button>
      </Card>
    </div>
  )
}
