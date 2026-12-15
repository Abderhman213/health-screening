import { ArrowLeft, ArrowRight } from 'lucide-react'
import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router'
import { api } from '../api'
import { useAuth } from '../auth'
import { Button, Card, ErrorText, Label, OptionCards, ProgressBar, UnitInput } from '../components/ui'
import { useI18n } from '../i18n'

// Field definitions match backend/app/schemas Answers exactly.
const yesNo = (t) => [{ value: true, label: t('opt.yes') }, { value: false, label: t('opt.no') }]
const list = (t, ns, values) => values.map((v) => ({ value: v, label: t(`opt.${ns}.${v}`) }))

const STEPS = (t) => [
  { key: 'about', fields: [
    { name: 'age', type: 'number', unit: t('units.years'), min: 18, max: 100 },
    { name: 'sex', options: [{ value: 'male', label: t('opt.male') }, { value: 'female', label: t('opt.female') }] },
    { name: 'height_cm', type: 'number', unit: t('units.cm'), min: 120, max: 230 },
    { name: 'weight_kg', type: 'number', unit: t('units.kg'), min: 30, max: 300 },
  ] },
  { key: 'health', fields: [
    { name: 'general_health', options: [1, 2, 3, 4, 5].map((v) => ({ value: v, label: t(`opt.gh.${v}`) })) },
    { name: 'diabetes_known', optional: true, options: [...yesNo(t), { value: null, label: t('opt.unknown') }] },
    { name: 'high_cholesterol', optional: true, options: [...yesNo(t), { value: null, label: t('opt.unknown') }] },
    { name: 'kidney_disease', options: yesNo(t) },
  ] },
  { key: 'mind', hint: t('q.mindHint'), fields: [
    { name: 'poor_mental_days', type: 'number', unit: t('units.days'), min: 0, max: 30, optional: true },
    { name: 'depression_known', optional: true, options: [...yesNo(t), { value: null, label: t('opt.unknown') }] },
  ] },
  { key: 'habits', fields: [
    { name: 'smoking', options: list(t, 'smoking', ['never', 'former', 'current']) },
    { name: 'physically_active', options: yesNo(t) },
    { name: 'activity_days', options: [0, 1, 2, 3].map((v) => ({ value: v, label: t(`opt.days.${v}`) })) },
    { name: 'heavy_alcohol', options: yesNo(t) },
    { name: 'alcohol_freq', options: list(t, 'freq', ['no', 'Sometimes', 'Frequently', 'Always']) },
    { name: 'screen_hours', options: [0, 1, 2].map((v) => ({ value: v, label: t(`opt.screen.${v}`) })) },
    { name: 'transport', options: list(t, 'transport', ['Walking', 'Bike', 'Public_Transportation', 'Automobile', 'Motorbike']) },
  ] },
  { key: 'food', fields: [
    { name: 'family_history_overweight', options: yesNo(t) },
    { name: 'high_calorie_food_often', options: yesNo(t) },
    { name: 'vegetables_freq', options: [1, 2, 3].map((v) => ({ value: v, label: t(`opt.veg.${v}`) })) },
    { name: 'main_meals', options: [1, 2, 3, 4].map((v) => ({ value: v, label: t(`opt.meals.${v}`) })) },
    { name: 'snacking', options: list(t, 'freq', ['no', 'Sometimes', 'Frequently', 'Always']) },
    { name: 'water_litres', options: [1, 2, 3].map((v) => ({ value: v, label: t(`opt.water.${v}`) })) },
    { name: 'monitors_calories', options: yesNo(t) },
  ] },
]

export default function Screening() {
  const { t } = useI18n()
  const { user, token } = useAuth()
  const nav = useNavigate()
  const steps = STEPS(t)
  const [i, setI] = useState(0)
  const [a, setA] = useState({ age: user?.age ?? '', sex: user?.sex ?? undefined })
  const [errors, setErrors] = useState({})
  const [busy, setBusy] = useState(false)
  const [netErr, setNetErr] = useState('')
  if (!user?.consented_at) return <Navigate to="/consent" replace />

  const step = steps[i]
  const set = (name, v) => { setA({ ...a, [name]: v }); setErrors({ ...errors, [name]: undefined }) }

  const validate = () => {
    const e = {}
    for (const f of step.fields) {
      const v = a[f.name]
      if (f.type === 'number') {
        const n = Number(v)
        if (v === '' || v === undefined) { if (!f.optional) e[f.name] = t('errors.required') }
        else if (Number.isNaN(n) || n < f.min || n > f.max) e[f.name] = t('errors.range', { min: f.min, max: f.max })
      } else if (v === undefined && !f.optional) e[f.name] = t('errors.required')
    }
    setErrors(e)
    return Object.keys(e).length === 0
  }

  const next = async () => {
    if (!validate()) return
    if (i < steps.length - 1) { setI(i + 1); window.scrollTo({ top: 0 }); return }
    setBusy(true); setNetErr('')
    const body = { ...a, age: Number(a.age), height_cm: Number(a.height_cm), weight_kg: Number(a.weight_kg),
                   high_cholesterol: a.high_cholesterol ?? null, diabetes_known: a.diabetes_known ?? null,
                   depression_known: a.depression_known ?? null,
                   poor_mental_days: a.poor_mental_days === '' || a.poor_mental_days === undefined ? null : Number(a.poor_mental_days) }
    try {
      const res = await api('/screenings', { method: 'POST', body, token })
      nav(`/results/${res.id}`, { state: res })
    } catch (x) { setNetErr(x.status === 0 ? t('errors.network') : String(x.message)) }
    setBusy(false)
  }

  return (
    <div className="max-w-wizard mx-auto flex flex-col gap-6">
      <ProgressBar value={(i + 1) / steps.length}
        label={`${t('wizard.step', { n: i + 1, total: steps.length })}: ${t(`wizard.steps.${step.key}`)}`} />
      <Card className="p-6 sm:p-8 flex flex-col gap-8">
        {step.hint && <p className="text-label text-ink-2 p-3 rounded-sm bg-subtle">{step.hint}</p>}
        {step.fields.map((f) => (
          <div key={f.name}>
            <Label htmlFor={f.name}>{t(`q.${f.name}`)}</Label>
            {f.type === 'number'
              ? <UnitInput id={f.name} unit={f.unit} min={f.min} max={f.max} value={a[f.name] ?? ''} error={errors[f.name]}
                  onChange={(e) => set(f.name, e.target.value)} />
              : <OptionCards name={f.name} options={f.options} value={a[f.name]} onChange={(v) => set(f.name, v)}
                  columns={f.options.length > 4 ? 2 : 2} />}
            <ErrorText>{errors[f.name]}</ErrorText>
          </div>
        ))}
        <ErrorText>{netErr}</ErrorText>
      </Card>
      <div className="flex justify-between gap-3">
        <Button variant="outline" size="lg" onClick={() => setI(i - 1)} disabled={i === 0}>
          <ArrowRight size={20} className="rtl:inline ltr:hidden" /><ArrowLeft size={20} className="ltr:inline rtl:hidden" />
          {t('wizard.back')}
        </Button>
        <Button size="lg" onClick={next} loading={busy}>
          {busy ? t('wizard.sending') : i === steps.length - 1 ? t('wizard.submit') : t('wizard.next')}
          {!busy && <><ArrowLeft size={20} className="rtl:inline ltr:hidden" /><ArrowRight size={20} className="ltr:inline rtl:hidden" /></>}
        </Button>
      </div>
    </div>
  )
}
