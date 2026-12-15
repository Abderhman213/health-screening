import { Check, Loader2 } from 'lucide-react'

const VARIANTS = {
  primary: 'bg-primary-600 text-white hover:bg-primary-700 active:bg-primary-800 shadow-sm',
  secondary: 'bg-primary-50 text-primary-600 border border-primary-600 hover:bg-primary-50/70',
  outline: 'bg-surface text-ink border border-border-strong hover:bg-subtle',
  ghost: 'text-ink-2 hover:bg-subtle',
}
const SIZES = {
  lg: 'h-control-lg px-6 rounded-md text-label',
  md: 'h-control-md px-4.5 rounded-md text-label',
  sm: 'h-control-sm px-3 rounded-sm text-caption',
}

export function Button({ variant = 'primary', size = 'md', loading, className = '', children, ...props }) {
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 font-medium transition-colors disabled:opacity-50 disabled:pointer-events-none ${VARIANTS[variant]} ${SIZES[size]} ${className}`}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading && <Loader2 size={16} className="animate-spin" />}
      {children}
    </button>
  )
}

export function Card({ className = '', children }) {
  return <div className={`bg-surface border border-border rounded-lg ${className}`}>{children}</div>
}

export function Label({ htmlFor, children }) {
  return <label htmlFor={htmlFor} className="block text-label font-medium text-ink mb-2">{children}</label>
}

export function ErrorText({ children }) {
  if (!children) return null
  return <p role="alert" className="mt-2 text-caption text-error">{children}</p>
}

export function TextInput({ id, error, className = '', ...props }) {
  return (
    <input
      id={id}
      aria-invalid={!!error}
      className={`w-full h-control-lg px-4 rounded-sm bg-surface border text-body text-ink placeholder:text-ink-3
        ${error ? 'border-error border-focus' : 'border-border-strong hover:border-ink-3 focus:border-primary-600 focus:border-focus'} ${className}`}
      {...props}
    />
  )
}

/** Number input with a fixed unit suffix (kg, cm...). Numbers always LTR. */
export function UnitInput({ id, unit, error, ...props }) {
  return (
    <div className={`flex h-control-lg rounded-sm border bg-surface overflow-hidden
      ${error ? 'border-error border-focus' : 'border-border-strong focus-within:border-primary-600 focus-within:border-focus'}`}>
      <input id={id} type="number" inputMode="decimal" aria-invalid={!!error}
        className="num flex-1 min-w-0 px-4 text-body text-ink bg-transparent outline-none text-start" {...props} />
      <span className="num flex items-center px-4 bg-subtle text-label text-ink-2 border-s border-border">{unit}</span>
    </div>
  )
}

/** Full-card answer options instead of small radio buttons. */
export function OptionCards({ name, options, value, onChange, columns = 2 }) {
  return (
    <div role="radiogroup" aria-label={name} className={`grid gap-3 ${columns === 1 ? '' : 'sm:grid-cols-2'}`}>
      {options.map((o) => {
        const selected = value === o.value
        return (
          <button type="button" role="radio" aria-checked={selected} key={String(o.value)}
            onClick={() => onChange(o.value)}
            className={`min-h-13 p-4 rounded-md border-focus text-start text-body flex items-center justify-between gap-3 transition-colors
              ${selected ? 'bg-primary-50 border-primary-600 text-ink' : 'bg-surface border-border text-ink hover:border-border-strong'}`}>
            <span>{o.label}</span>
            {selected && <Check size={20} className="text-primary-600 shrink-0" />}
          </button>
        )
      })}
    </div>
  )
}

export function ProgressBar({ value, label }) {
  return (
    <div>
      <p className="text-label text-ink-2 mb-2">{label}</p>
      <div className="h-2 rounded-full bg-border overflow-hidden" role="progressbar" aria-valuenow={Math.round(value * 100)}>
        <div className="h-full bg-primary-600 rounded-full transition-all" style={{ inlineSize: `${value * 100}%` }} />
      </div>
    </div>
  )
}

export function Disclaimer({ children }) {
  return (
    <div className="p-4 rounded-md bg-medium-bg border border-medium-border text-label text-medium">{children}</div>
  )
}
