import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api'
import { useAuth } from '../auth'
import { Card } from './ui'
import { useI18n } from '../i18n'

const CONDS = ['diabetes', 'hypertension', 'cardiovascular', 'obesity']
const C = (n) => `var(--color-${n})`
const AXIS = { fontSize: 12, fill: 'var(--color-ink-2)' }
const pct = (v) => `${v}%`

function Panel({ title, children, className = '' }) {
  return (
    <Card className={`p-6 shadow-sm ${className}`}>
      <h3 className="text-h3 font-semibold mb-4">{title}</h3>
      {children}
    </Card>
  )
}

/** Where the person's BMI sits on the WHO scale (15-40). */
function BmiScale({ bmi }) {
  const { t } = useI18n()
  const lo = 15, hi = 40
  const pos = Math.min(Math.max((bmi - lo) / (hi - lo), 0), 1) * 100
  const bands = [
    { key: 'under', to: 18.5, cls: 'bg-ai-bg' }, { key: 'normal', to: 25, cls: 'bg-low-bg' },
    { key: 'over', to: 30, cls: 'bg-medium-bg' }, { key: 'obese', to: hi, cls: 'bg-high-bg' },
  ]
  let from = lo
  return (
    <div dir="ltr">
      <div className="relative h-10 flex rounded-sm overflow-hidden border border-border">
        {bands.map((b) => {
          const w = ((b.to - from) / (hi - lo)) * 100; from = b.to
          return <div key={b.key} className={`${b.cls} grid place-items-center text-caption text-ink-2`} style={{ inlineSize: `${w}%` }}>{t(`insights.bmiBands.${b.key}`)}</div>
        })}
        <div className="absolute inset-y-0 w-1 bg-ink rounded-full" style={{ insetInlineStart: `calc(${pos}% - 2px)` }} />
      </div>
      <div className="flex justify-between text-caption text-ink-3 mt-1 num"><span>15</span><span>18.5</span><span>25</span><span>30</span><span>40</span></div>
      <p className="mt-2 text-center"><span className="num text-h2 font-bold">{bmi}</span></p>
    </div>
  )
}

export default function Insights({ screening }) {
  const { t } = useI18n()
  const { token } = useAuth()
  const [bench, setBench] = useState([])
  const [history, setHistory] = useState([])
  useEffect(() => {
    api('/benchmarks', { token }).then(setBench).catch(() => {})
    api('/screenings', { token }).then(setHistory).catch(() => {})
  }, [token, screening.id])

  const mine = Object.fromEntries(screening.predictions.map((p) => [p.condition, p.risk_score]))
  const avg = Object.fromEntries(bench.map((b) => [b.condition, b.avg_risk]))
  const compare = CONDS.map((c) => ({
    name: t(`result.cond.${c}`), you: Math.round((mine[c] ?? 0) * 100), avg: Math.round((avg[c] ?? 0) * 100),
  }))
  const trend = [...history].reverse().map((s, i) => ({
    name: `#${i + 1}`,
    ...Object.fromEntries(s.predictions.map((p) => [p.condition, Math.round(p.risk_score * 100)])),
  }))
  const condName = (k) => t(`result.cond.${k}`)

  return (
    <section className="flex flex-col gap-6">
      <h2 className="text-h2 font-semibold">{t('insights.title')}</h2>
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title={t('insights.compare')}>
          <div className="h-72" dir="ltr">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={compare} barGap={4}>
                <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                <XAxis dataKey="name" tick={AXIS} /><YAxis tick={AXIS} tickFormatter={pct} domain={[0, 100]} />
                <Tooltip formatter={(v, k) => [pct(v), t(`insights.${k}`)]} />
                <Legend formatter={(k) => t(`insights.${k}`)} />
                <Bar dataKey="you" fill={C('primary-600')} radius={[6, 6, 0, 0]} />
                <Bar dataKey="avg" fill={C('border-strong')} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
        <Panel title={t('insights.bmi')}><BmiScale bmi={screening.bmi} /></Panel>
        <Panel title={t('insights.trend')} className="lg:col-span-2">
          {trend.length < 2 ? <p className="text-ink-2">{t('insights.trendEmpty')}</p> : (
            <div className="h-72" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                  <XAxis dataKey="name" tick={AXIS} /><YAxis tick={AXIS} tickFormatter={pct} domain={[0, 100]} />
                  <Tooltip formatter={(v, k) => [pct(v), condName(k)]} /><Legend formatter={condName} />
                  {CONDS.map((c) => <Line key={c} isAnimationActive={false} dataKey={c} stroke={C(`chart-${c}`)} strokeWidth={2.5} dot={{ r: 4 }} />)}
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </Panel>
      </div>
    </section>
  )
}
