import { Download, Inbox } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { downloadReport } from '../reports'
import { Button, Card } from '../components/ui'
import { useI18n } from '../i18n'

const STATUSES = ['open', 'contacted', 'closed']

function CaseRow({ c, onSaved }) {
  const { t, lang } = useI18n()
  const { token } = useAuth()
  const [status, setStatus] = useState(c.status)
  const [note, setNote] = useState(c.note)
  const [busy, setBusy] = useState(false)
  const [saved, setSaved] = useState(false)
  const save = async () => {
    setBusy(true)
    await api(`/follow-ups/${c.follow_up_id}`, { method: 'PATCH', token, body: { status, note } })
    setBusy(false); setSaved(true); onSaved()
  }
  return (
    <Card className="p-4 sm:p-6 grid gap-4 lg:grid-cols-12 items-center">
      <div className="lg:col-span-3">
        <p className="font-semibold">{c.name}</p>
        <p className="text-caption text-ink-2 num text-start">{c.email}</p>
      </div>
      <div className="lg:col-span-2 flex items-center gap-2">
        <span className="px-3 py-1 rounded-xs border text-caption font-medium bg-high-bg text-high border-high-border">
          {t(`result.cond.${c.condition}`)}
        </span>
        <span className="num font-semibold">{Math.round(c.risk_score * 100)}%</span>
      </div>
      <select value={status} onChange={(e) => { setStatus(e.target.value); setSaved(false) }}
        aria-label={t('staff.status')}
        className="lg:col-span-2 h-control-md px-3 rounded-sm border border-border-strong bg-surface text-label">
        {STATUSES.map((s) => <option key={s} value={s}>{t(`staff.${s}`)}</option>)}
      </select>
      <input value={note} onChange={(e) => { setNote(e.target.value); setSaved(false) }} placeholder={t('staff.notePlaceholder')}
        aria-label={t('staff.note')}
        className="lg:col-span-3 h-control-md px-3 rounded-sm border border-border-strong bg-surface text-label" />
      <div className="lg:col-span-2 flex gap-2 justify-end">
        <Button size="sm" onClick={save} loading={busy}>{saved ? t('staff.saved') : t('staff.save')}</Button>
        <Button size="sm" variant="outline" onClick={() => downloadReport(c.screening_id, lang, token)} aria-label={t('staff.report')}>
          <Download size={16} />
        </Button>
      </div>
    </Card>
  )
}

export default function Staff() {
  const { t } = useI18n()
  const { token } = useAuth()
  const [cases, setCases] = useState(null)
  const load = () => api('/staff/high-risk', { token }).then(setCases).catch(() => setCases([]))
  useEffect(() => { load() }, []) // eslint-disable-line react-hooks/exhaustive-deps
  if (cases === null) return null
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-h1 font-bold">{t('staff.title')}</h1>
        <p className="text-ink-2">{t('staff.subtitle')} · <span className="num">{cases.length}</span></p>
      </div>
      {cases.length === 0
        ? <Card className="p-8 flex flex-col items-center gap-3 text-ink-2"><Inbox size={32} />{t('staff.empty')}</Card>
        : cases.map((c) => <CaseRow key={c.follow_up_id} c={c} onSaved={() => {}} />)}
    </div>
  )
}
