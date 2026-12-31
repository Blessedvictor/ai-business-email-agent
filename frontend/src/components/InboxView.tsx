import { useMemo, useState } from 'react'
import { Mail, MailOpen, ShieldAlert, Trash2 } from 'lucide-react'
import type { EmailRecord } from '../types'

const URGENCY_STYLES: Record<string, string> = {
  critical: 'bg-red-500/20 text-red-300 border-red-500/30',
  high: 'bg-amber-500/20 text-amber-300 border-amber-500/30',
  normal: 'bg-sky-500/20 text-sky-300 border-sky-500/30',
  low: 'bg-slate-600/30 text-slate-300 border-slate-500/30',
}

const SENTIMENT_STYLES: Record<string, string> = {
  positive: 'bg-emerald-500/20 text-emerald-300',
  negative: 'bg-rose-500/20 text-rose-300',
  mixed: 'bg-amber-500/20 text-amber-300',
  neutral: 'bg-slate-700 text-slate-300',
}

export function InboxView({
  emails,
  onOpenEmail,
  onToggleRead,
  onRequestDelete,
}: {
  emails: EmailRecord[]
  onOpenEmail: (id: number) => void
  onToggleRead: (id: number, read: boolean) => void
  onRequestDelete: (email: EmailRecord) => void
}) {
  const [filter, setFilter] = useState<'all' | 'unread' | 'urgent'>('all')
  const [categoryFilter, setCategoryFilter] = useState<string>('all')

  const categories = useMemo(() => {
    const set = new Set<string>()
    emails.forEach((e) => {
      if (e.analysis?.category) set.add(e.analysis.category)
    })
    return ['all', ...Array.from(set)]
  }, [emails])

  const filtered = useMemo(() => {
    return emails.filter((e) => {
      if (filter === 'unread' && e.is_read) return false
      if (filter === 'urgent' && !['critical', 'high'].includes(e.analysis?.urgency || '')) {
        return false
      }
      if (categoryFilter !== 'all' && e.analysis?.category !== categoryFilter) {
        return false
      }
      return true
    })
  }, [emails, filter, categoryFilter])

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-[#F8F5EE]">Inbox ({filtered.length})</h2>
          <p className="text-sm text-[#94A3B8]">
            Filter by urgency, read state, or business category. Deletes require server approval.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {(['all', 'unread', 'urgent'] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setFilter(tab)}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold capitalize cursor-pointer ${
                filter === tab
                  ? 'bg-[#D4AF37] text-[#0B132B]'
                  : 'border border-[#24345A] bg-[#111C3A] text-[#CBD5E1]'
              }`}
            >
              {tab}
            </button>
          ))}
          <select
            aria-label="Filter by category"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="rounded-xl border border-[#24345A] bg-[#111C3A] px-3 py-1.5 text-xs text-[#F8F5EE]"
          >
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat === 'all' ? 'All categories' : cat.replace('_', ' ')}
              </option>
            ))}
          </select>
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-[#24345A] bg-[#111C3A]/60 p-8 text-center text-sm text-[#94A3B8]">
          No emails match the current filters.
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map((email) => {
            const analysis = email.analysis
            const injection = Boolean(analysis?.extracted_entities?.injection_detected)
            return (
              <div
                key={email.id}
                onClick={() => onOpenEmail(email.id)}
                className={`rounded-2xl border p-4 transition hover:border-[#D4AF37]/60 cursor-pointer ${
                  email.is_read
                    ? 'border-[#24345A] bg-[#0F1834]/80'
                    : 'border-[#D4AF37]/40 bg-[#14224A]'
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold text-[#F8F5EE]">
                        {email.subject}
                      </span>
                      {!email.is_read && (
                        <span className="h-2 w-2 rounded-full bg-[#D4AF37]" title="Unread" />
                      )}
                    </div>
                    <p className="mt-0.5 text-xs text-[#94A3B8]">
                      From <span className="text-[#E2E8F0]">{email.sender}</span>
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5">
                    {injection && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-red-500/20 px-2.5 py-0.5 text-[11px] font-semibold text-red-300">
                        <ShieldAlert className="h-3 w-3" />
                        Injection Blocked
                      </span>
                    )}
                    {analysis && (
                      <>
                        <span
                          className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                            URGENCY_STYLES[analysis.urgency] || URGENCY_STYLES.normal
                          }`}
                        >
                          {analysis.urgency}
                        </span>
                        <span className="rounded-full bg-[#1E2E52] px-2.5 py-0.5 text-[11px] font-medium text-[#CBD5E1]">
                          {analysis.category.replace('_', ' ')}
                        </span>
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium ${
                            SENTIMENT_STYLES[analysis.sentiment] || SENTIMENT_STYLES.neutral
                          }`}
                        >
                          {analysis.sentiment}
                        </span>
                      </>
                    )}
                  </div>
                </div>

                <p className="mt-2 line-clamp-2 text-sm text-[#CBD5E1]">{email.body}</p>

                <div
                  className="mt-3 flex flex-wrap items-center gap-2"
                  onClick={(e) => e.stopPropagation()}
                >
                  <button
                    type="button"
                    onClick={() => onToggleRead(email.id, !email.is_read)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-[#24345A] bg-[#0B132B] px-2.5 py-1 text-xs text-[#CBD5E1] hover:border-[#D4AF37] cursor-pointer"
                  >
                    {email.is_read ? (
                      <>
                        <Mail className="h-3.5 w-3.5" /> Mark Unread
                      </>
                    ) : (
                      <>
                        <MailOpen className="h-3.5 w-3.5" /> Mark Read
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    onClick={() => onRequestDelete(email)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-red-500/30 bg-red-500/10 px-2.5 py-1 text-xs text-red-300 hover:bg-red-500/20 cursor-pointer"
                  >
                    <Trash2 className="h-3.5 w-3.5" /> Delete (Approval)
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
