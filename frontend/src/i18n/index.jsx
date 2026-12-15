import { createContext, useContext, useEffect, useState } from 'react'
import ar from './ar.json'
import en from './en.json'

const DICTS = { ar, en }
const I18nContext = createContext(null)

function lookup(dict, key) {
  return key.split('.').reduce((o, k) => (o == null ? undefined : o[k]), dict)
}

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('lang') || 'ar')
  useEffect(() => {
    document.documentElement.lang = lang
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr'
    localStorage.setItem('lang', lang)
  }, [lang])
  const t = (key, vars = {}) => {
    let s = lookup(DICTS[lang], key) ?? lookup(en, key) ?? key
    if (typeof s === 'string') for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, v)
    return s
  }
  const toggle = () => setLang((l) => (l === 'ar' ? 'en' : 'ar'))
  return <I18nContext.Provider value={{ lang, t, toggle }}>{children}</I18nContext.Provider>
}

export const useI18n = () => useContext(I18nContext)
