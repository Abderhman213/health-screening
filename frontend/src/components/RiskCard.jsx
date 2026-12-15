import { Activity, Droplet, HeartPulse, Scale, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useI18n } from '../i18n'

const ICONS = { diabetes: Droplet, hypertension: Activity, cardiovascular: HeartPulse, obesity: Scale }
const LEVEL = {
  low: 'bg-low-bg text-low border-low-border',
  medium: 'bg-medium-bg text-medium border-medium-border',
  high: 'bg-high-bg text-high border-high-border',
}
const BAR = { low: 'bg-low', medium: 'bg-medium', high: 'bg-high' }

export default function RiskCard({ prediction }) {
  const { t, lang } = useI18n()
  const [open, setOpen] = useState(false)
  const { condition, risk_score, risk_level, top_factors } = prediction
  const Icon = ICONS[condition]
  const factorName = (f) => (lang === 'ar' ? t(`result.factorLabels.${f.label}`) : f.label)
  const pct = Math.round(risk_score * 100)
  return (
    <article className="bg-surface border border-border rounded-lg p-6 flex flex-col gap-4 shadow-sm">
      <header className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="size-10 rounded-md bg-primary-50 text-primary-600 grid place-items-center"><Icon size={24} strokeWidth={1.75} /></span>
          <h3 className="text-h3 font-semibold">{t(`result.cond.${condition}`)}</h3>
        </div>
        <span className={`px-3 py-1 rounded-xs border text-caption font-medium ${LEVEL[risk_level]}`}>
          {t(`result.level.${risk_level}`)}
        </span>
      </header>

      <div>
        <p className="num text-metric font-bold text-start">{pct}%</p>
        <div className="mt-2 h-2 rounded-full bg-subtle overflow-hidden">
          <div className={`h-full rounded-full ${BAR[risk_level]}`} style={{ inlineSize: `${Math.max(pct, 2)}%` }} />
        </div>
      </div>

      <div className="p-3 rounded-sm bg-ai-bg border border-ai-border">
        <p className="flex items-center gap-2 font-medium mb-3 text-label text-ai"><Sparkles size={16} /> {t('result.factors')}</p>
        <ul className="flex flex-col gap-2">
          {top_factors.map((f) => {
            const max = Math.max(...top_factors.map((x) => Math.abs(x.impact)), 0.001)
            const up = f.impact > 0
            return (
              <li key={f.feature} className="text-caption">
                <div className="flex justify-between gap-2 text-ink">
                  <span>{factorName(f)}</span>
                  <span className={up ? 'text-high' : 'text-low'}>{up ? t('insights.raises') : t('insights.lowers')}</span>
                </div>
                <div className="mt-1 h-2 rounded-full bg-surface overflow-hidden">
                  <div className={`h-full rounded-full ${up ? 'bg-high' : 'bg-low'}`} style={{ inlineSize: `${Math.max((Math.abs(f.impact) / max) * 100, 6)}%` }} />
                </div>
              </li>
            )
          })}
        </ul>
      </div>

      <p className="text-label text-ink-2">{t(`result.advice.${risk_level}`)}</p>
      {open && (
        <ul className="list-disc ps-5 text-label text-ink flex flex-col gap-1">
          {t(`result.tips.${condition}`).map((tip) => <li key={tip}>{tip}</li>)}
          {risk_level === 'high' && <li className="font-medium text-high">{t('result.seeDoctor')}</li>}
        </ul>
      )}
      <button type="button" onClick={() => setOpen(!open)} aria-expanded={open}
        className="mt-auto h-control-md px-4.5 rounded-md text-label font-medium bg-primary-50 text-primary-600 border border-primary-600 hover:bg-subtle">
        {open ? t('result.hideTips') : t('result.prevention')}
      </button>
    </article>
  )
}
