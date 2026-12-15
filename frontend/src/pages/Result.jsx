import { Download, RotateCcw, TriangleAlert } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router'
import { api } from '../api'
import { useAuth } from '../auth'
import RiskCard from '../components/RiskCard'
import { Button, Disclaimer } from '../components/ui'
import { useI18n } from '../i18n'

const ORDER = ['diabetes', 'hypertension', 'cardiovascular', 'obesity']

export default function Result() {
  const { t } = useI18n()
  const { id } = useParams()
  const { state } = useLocation()
  const { token } = useAuth()
  const [s, setS] = useState(state)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (!s || String(s.id) !== id) api(`/screenings/${id}`, { token }).then(setS).catch(() => setS(null))
  }, [id]) // eslint-disable-line react-hooks/exhaustive-deps

  const downloadPdf = async () => {
    setBusy(true)
    const res = await api(`/screenings/${id}/report.pdf`, { token, raw: true })
    const url = URL.createObjectURL(await res.blob())
    const link = Object.assign(document.createElement('a'), { href: url, download: `screening-${id}.pdf` })
    link.click(); URL.revokeObjectURL(url); setBusy(false)
  }

  if (!s) return null
  const preds = [...s.predictions].sort((x, y) => ORDER.indexOf(x.condition) - ORDER.indexOf(y.condition))
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-h1 font-bold">{t('result.title')}</h1>
          <p className="text-ink-2 mt-1">{t('result.bmi')}: <span className="num font-semibold text-ink">{s.bmi}</span></p>
        </div>
        <div className="flex gap-3">
          <Button variant="outline" onClick={downloadPdf} loading={busy}><Download size={16} />{t('result.pdf')}</Button>
          <Link to="/screening"><Button variant="ghost"><RotateCcw size={16} />{t('result.again')}</Button></Link>
        </div>
      </div>
      <Disclaimer><span className="flex items-center gap-2"><TriangleAlert size={16} />{t('result.disclaimer')}</span></Disclaimer>
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">
        {preds.map((p) => <RiskCard key={p.condition} prediction={p} />)}
      </div>
      <p className="text-caption text-ink-3">{t('result.aiNote')}</p>
    </div>
  )
}
