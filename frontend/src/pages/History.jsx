import { ChevronLeft, ChevronRight } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { api } from '../api'
import { useAuth } from '../auth'
import { Button, Card } from '../components/ui'
import { useI18n } from '../i18n'

const DOT = { low: 'bg-low', medium: 'bg-medium', high: 'bg-high' }

export default function History() {
  const { t, lang } = useI18n()
  const { token } = useAuth()
  const [items, setItems] = useState(null)
  useEffect(() => { api('/screenings', { token }).then(setItems).catch(() => setItems([])) }, [token])
  if (items === null) return null
  const fmt = new Intl.DateTimeFormat(lang === 'ar' ? 'ar-EG-u-nu-latn' : 'en-GB', { dateStyle: 'medium', timeStyle: 'short' })
  return (
    <div className="max-w-wizard mx-auto flex flex-col gap-6">
      <h1 className="text-h1 font-bold">{t('history.title')}</h1>
      {items.length === 0 && (
        <Card className="p-8 text-center flex flex-col items-center gap-4">
          <p className="text-ink-2">{t('history.empty')}</p>
          <Link to="/screening"><Button>{t('history.start')}</Button></Link>
        </Card>
      )}
      {items.map((s) => (
        <Link key={s.id} to={`/results/${s.id}`} state={s}>
          <Card className="p-4 sm:p-6 flex items-center justify-between gap-4 hover:shadow-md transition-shadow">
            <div className="flex flex-col gap-2">
              <span className="text-label text-ink-2">{fmt.format(new Date(s.created_at))}</span>
              <div className="flex flex-wrap gap-3">
                {s.predictions.map((p) => (
                  <span key={p.condition} className="inline-flex items-center gap-2 text-label">
                    <span className={`size-2 rounded-full ${DOT[p.risk_level]}`} />{t(`result.cond.${p.condition}`)}
                  </span>
                ))}
              </div>
            </div>
            <ChevronRight size={20} className="text-ink-3 flip" />
          </Card>
        </Link>
      ))}
    </div>
  )
}
