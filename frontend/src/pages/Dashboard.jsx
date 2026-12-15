import { Activity, ClipboardList, TriangleAlert, Users } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api'
import { useAuth } from '../auth'
import { Card } from '../components/ui'
import { useI18n } from '../i18n'

const CONDS = ['diabetes', 'hypertension', 'cardiovascular', 'obesity']
const LEVELS = ['low', 'medium', 'high']
const C = (name) => `var(--color-${name})`
const AXIS = { fontSize: 12, fill: 'var(--color-ink-2)' }

function Kpi({ icon: Icon, label, value, accent }) {
  return (
    <Card className="p-6 flex items-center gap-4 shadow-sm">
      <span className={`size-12 rounded-md grid place-items-center ${accent ? 'bg-high-bg text-high' : 'bg-primary-50 text-primary-600'}`}>
        <Icon size={24} strokeWidth={1.75} />
      </span>
      <div>
        <p className="text-label text-ink-2">{label}</p>
        <p className="num text-metric font-bold text-start">{value}</p>
      </div>
    </Card>
  )
}

function Panel({ title, children }) {
  return (
    <Card className="p-6 shadow-sm">
      <h2 className="text-h3 font-semibold mb-4">{title}</h2>
      <div className="h-72" dir="ltr">{children}</div>
    </Card>
  )
}

export default function Dashboard() {
  const { t } = useI18n()
  const { token } = useAuth()
  const [d, setD] = useState(null)
  useEffect(() => { api('/reports/population', { token }).then(setD) }, [token])
  if (!d) return null

  const count = (rows, pred) => rows.filter(pred).reduce((s, r) => s + r.count, 0)
  const byCondition = CONDS.map((c) => ({
    name: t(`result.cond.${c}`),
    ...Object.fromEntries(LEVELS.map((l) => [l, count(d.by_condition, (r) => r.condition === c && r.level === l)])),
  }))
  const ages = ['18-29', '30-44', '45-59', '60+']
  const byAge = ages.map((g) => ({
    name: g, ...Object.fromEntries(CONDS.map((c) => [c, count(d.by_age_group, (r) => r.age_group === g && r.condition === c && r.level === 'high')])),
  }))
  const bySex = ['male', 'female'].map((s) => ({
    name: t(`dash.${s}`), ...Object.fromEntries(CONDS.map((c) => [c, count(d.by_sex, (r) => r.sex === s && r.condition === c && r.level === 'high')])),
  }))
  const totalPreds = count(d.by_condition, () => true)
  const highPreds = count(d.by_condition, (r) => r.level === 'high')
  const share = totalPreds ? Math.round((highPreds / totalPreds) * 100) : 0
  const condName = (k) => t(`result.cond.${k}`)
  const levelName = (k) => t(`result.level.${k}`)
  const fmtNum = new Intl.NumberFormat('en-US')

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-h1 font-bold">{t('dash.title')}</h1>
        <p className="text-ink-2">{t('dash.subtitle')}</p>
      </div>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <Kpi icon={ClipboardList} label={t('dash.screenings')} value={fmtNum.format(d.total_screenings)} />
        <Kpi icon={Users} label={t('dash.people')} value={fmtNum.format(d.total_people)} />
        <Kpi icon={TriangleAlert} label={t('dash.highShare')} value={`${share}%`} accent />
        <Kpi icon={Activity} label={t('dash.highCount')} value={fmtNum.format(highPreds)} accent />
      </div>
      {d.total_screenings === 0 ? <Card className="p-8 text-center text-ink-2">{t('dash.empty')}</Card> : (
        <div className="grid gap-6 lg:grid-cols-2">
          <Panel title={t('dash.byCondition')}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byCondition}>
                <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                <XAxis dataKey="name" tick={AXIS} /><YAxis tick={AXIS} allowDecimals={false} />
                <Tooltip formatter={(v, k) => [v, levelName(k)]} />
                <Legend formatter={levelName} />
                {LEVELS.map((l) => <Bar key={l} dataKey={l} stackId="a" fill={C(l)} radius={l === 'high' ? [6, 6, 0, 0] : 0} />)}
              </BarChart>
            </ResponsiveContainer>
          </Panel>
          <Panel title={t('dash.byMonth')}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={d.by_month}>
                <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                <XAxis dataKey="month" tick={AXIS} /><YAxis tick={AXIS} allowDecimals={false} />
                <Tooltip formatter={(v) => [v, t('dash.count')]} />
                <Line isAnimationActive={false} type="monotone" dataKey="count" stroke={C('primary-600')} strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </Panel>
          <Panel title={t('dash.byAge')}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byAge}>
                <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                <XAxis dataKey="name" tick={AXIS} /><YAxis tick={AXIS} allowDecimals={false} />
                <Tooltip formatter={(v, k) => [v, condName(k)]} /><Legend formatter={condName} />
                {CONDS.map((c) => <Bar key={c} dataKey={c} fill={C(`chart-${c}`)} radius={[4, 4, 0, 0]} />)}
              </BarChart>
            </ResponsiveContainer>
          </Panel>
          <Panel title={t('dash.bySex')}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={bySex}>
                <CartesianGrid strokeDasharray="3 3" stroke={C('border')} vertical={false} />
                <XAxis dataKey="name" tick={AXIS} /><YAxis tick={AXIS} allowDecimals={false} />
                <Tooltip formatter={(v, k) => [v, condName(k)]} /><Legend formatter={condName} />
                {CONDS.map((c) => <Bar key={c} dataKey={c} fill={C(`chart-${c}`)} radius={[4, 4, 0, 0]} />)}
              </BarChart>
            </ResponsiveContainer>
          </Panel>
        </div>
      )}
    </div>
  )
}
