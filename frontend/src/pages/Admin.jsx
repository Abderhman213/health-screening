import { CheckCircle2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api } from '../api'
import { useAuth } from '../auth'
import { Button, Card } from '../components/ui'
import { useI18n } from '../i18n'

const th = 'px-4 py-3 text-start text-caption font-medium text-ink-2 bg-subtle'
const td = 'px-4 py-3 border-t border-border text-label'

export default function Admin() {
  const { t } = useI18n()
  const { token, user: me } = useAuth()
  const [users, setUsers] = useState([])
  const [models, setModels] = useState([])
  const load = () => {
    api('/admin/users', { token }).then(setUsers)
    api('/admin/models', { token }).then(setModels)
  }
  useEffect(load, []) // eslint-disable-line react-hooks/exhaustive-deps
  const setRole = async (id, role) => { await api(`/admin/users/${id}/role`, { method: 'PATCH', token, body: { role } }); load() }
  const activate = async (id) => { await api('/admin/models', { method: 'POST', token, body: { model_id: id } }); load() }
  const roleLabel = (r) => t(r === 'admin' ? 'admin.adminRole' : `admin.${r}`)
  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-h1 font-bold">{t('admin.title')}</h1>
      <section>
        <h2 className="text-h2 font-semibold mb-4">{t('admin.models')}</h2>
        <Card className="overflow-x-auto">
          <table className="w-full">
            <thead><tr><th className={th}>{t('admin.condition')}</th><th className={th}>{t('admin.version')}</th><th className={th}>{t('admin.algorithm')}</th>
              <th className={th}>ROC-AUC</th><th className={th}>Recall</th><th className={th}>{t('admin.active')}</th></tr></thead>
            <tbody>{models.map((m) => (
              <tr key={m.id}>
                <td className={td}>{t(`result.cond.${m.condition}`)}</td>
                <td className={`${td} num`}>{m.version}</td><td className={`${td} num`}>{m.algorithm}</td>
                <td className={`${td} num`}>{m.roc_auc?.toFixed(3)}</td><td className={`${td} num`}>{m.recall?.toFixed(3)}</td>
                <td className={td}>{m.is_active
                  ? <span className="inline-flex items-center gap-1 text-low"><CheckCircle2 size={16} />{t('admin.active')}</span>
                  : <Button size="sm" variant="outline" onClick={() => activate(m.id)}>{t('admin.activate')}</Button>}</td>
              </tr>))}</tbody>
          </table>
        </Card>
      </section>
      <section>
        <h2 className="text-h2 font-semibold mb-4">{t('admin.users')} <span className="num text-ink-2">({users.length})</span></h2>
        <Card className="overflow-x-auto">
          <table className="w-full">
            <thead><tr><th className={th}>{t('admin.name')}</th><th className={th}>{t('admin.email')}</th><th className={th}>{t('admin.role')}</th></tr></thead>
            <tbody>{users.map((u) => (
              <tr key={u.id}>
                <td className={td}>{u.name}</td><td className={`${td} num text-start`}>{u.email}</td>
                <td className={td}>
                  <select value={u.role} disabled={u.id === me.id} onChange={(e) => setRole(u.id, e.target.value)} aria-label={t('admin.role')}
                    className="h-control-sm px-2 rounded-sm border border-border-strong bg-surface text-label">
                    {['person', 'staff', 'admin'].map((r) => <option key={r} value={r}>{roleLabel(r)}</option>)}
                  </select>
                </td>
              </tr>))}</tbody>
          </table>
        </Card>
      </section>
    </div>
  )
}
