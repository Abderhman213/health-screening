import { api } from './api'

export async function downloadReport(id, lang, token) {
  const res = await api(`/screenings/${id}/report.pdf?lang=${lang}`, { token, raw: true })
  const url = URL.createObjectURL(await res.blob())
  const link = Object.assign(document.createElement('a'), { href: url, download: `screening-${id}-${lang}.pdf` })
  link.click()
  URL.revokeObjectURL(url)
}
