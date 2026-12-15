import { Brain, ClipboardList, HeartPulse, Stethoscope } from 'lucide-react'
import { Link } from 'react-router'
import { useAuth } from '../auth'
import { Button, Card, Disclaimer } from '../components/ui'
import { useI18n } from '../i18n'

const HOW_ICONS = [ClipboardList, Brain, Stethoscope]

export default function About() {
  const { t } = useI18n()
  const { user } = useAuth()
  const stats = [1, 2].map((i) => ({ value: t(`about.stat${i}`), text: t(`about.stat${i}Text`), src: t(`about.stat${i}Src`) }))
  return (
    <div className="max-w-wizard mx-auto flex flex-col gap-8">
      <div className="flex items-center gap-3">
        <HeartPulse size={32} className="text-primary-600" strokeWidth={1.75} />
        <h1 className="text-h1 font-bold">{t('about.title')}</h1>
      </div>
      <section className="flex flex-col gap-4">
        <h2 className="text-h2 font-semibold">{t('about.problemTitle')}</h2>
        <p className="text-ink-2">{t('about.problem')}</p>
        <div className="grid gap-4 sm:grid-cols-2">
          {stats.map((s) => (
            <Card key={s.src} className="p-6 shadow-sm">
              <p className="num text-metric font-bold text-high text-start">{s.value}</p>
              <p className="mt-2">{s.text}</p>
              <p className="mt-2 text-caption text-ink-3">{s.src}</p>
            </Card>
          ))}
        </div>
      </section>
      <section className="flex flex-col gap-4">
        <h2 className="text-h2 font-semibold">{t('about.solutionTitle')}</h2>
        <p className="text-ink-2">{t('about.solution')}</p>
      </section>
      <section className="flex flex-col gap-4">
        <h2 className="text-h2 font-semibold">{t('about.howTitle')}</h2>
        <ol className="grid gap-4 sm:grid-cols-3">
          {t('about.how').map((step, i) => {
            const Icon = HOW_ICONS[i]
            return (
              <Card key={step} className="p-6 flex flex-col gap-3">
                <span className="size-10 rounded-md bg-primary-50 text-primary-600 grid place-items-center"><Icon size={20} /></span>
                <p className="text-label"><span className="num font-semibold">{i + 1}.</span> {step}</p>
              </Card>
            )
          })}
        </ol>
      </section>
      <Disclaimer>{t('about.note')}</Disclaimer>
      <Link to={user ? '/screening' : '/register'} className="self-start"><Button size="lg">{t('about.cta')}</Button></Link>
    </div>
  )
}
