import { useEffect, useState } from 'react'
import { Check, Send, ShieldCheck, X } from 'lucide-react'
import { api } from '../api'
import type { ApprovalRecord } from '../types'

export function ComposeView({
  initialRecipient = '',
  initialSubject = '',
  initialBody = '',
  onSent,
}: {
  initialRecipient?: string
  initialSubject?: string
  initialBody?: string
  onSent: () => void
}) {
  const [sender, setSender] = useState('owner@lagostrade.ng')
  const [recipient, setRecipient] = useState(initialRecipient || 'accounts@dangotedistributors.ng')
  const [subject, setSubject] = useState(initialSubject || 'Re: Overdue Invoice #INV-4082')
  const [body, setBody] = useState(
    initialBody || 'Hello, we have verified the payment schedule and will confirm the transfer receipt shortly.',
  )
  const [pending, setPending] = useState<ApprovalRecord | null>(null)
  const [statusMsg, setStatusMsg] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    if (initialRecipient) setRecipient(initialRecipient)
    if (initialSubject) setSubject(initialSubject)
    if (initialBody) setBody(initialBody)
  }, [initialRecipient, initialSubject, initialBody])

  const submitForApproval = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    setStatusMsg('')
    try {
      const approval = await api.requestApproval('send_email', {
        sender,
        recipient,
        subject,
        body,
      })
      setPending(approval)
      setStatusMsg('Queued for server-side approval. Review and approve below to send.')
    } catch (err) {
      setStatusMsg((err as Error).message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleDecision = async (decision: 'approved' | 'rejected') => {
    if (!pending) return
    setSubmitting(true)
    try {
      const decided = await api.decideApproval(pending.approval_id, decision, {
        sender,
        recipient,
        subject,
        body,
      })
      setPending(null)
      setStatusMsg(
        decision === 'approved'
          ? `Approved & sent (Email #${decided.result?.email_id ?? ''}, simulated).`
          : 'Send request rejected — no email was sent.',
      )
      if (decision === 'approved') {
        onSent()
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-bold text-[#F8F5EE]">Compose Email</h2>
        <p className="text-sm text-[#94A3B8]">
          Simulated sending with mandatory server-side human approval before dispatch.
        </p>
      </div>

      <form
        onSubmit={submitForApproval}
        className="space-y-4 rounded-2xl border border-[#24345A] bg-[#111C3A] p-6"
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs text-[#94A3B8]">From</label>
            <input
              value={sender}
              onChange={(e) => setSender(e.target.value)}
              required
              className="w-full rounded-xl border border-[#24345A] bg-[#0B132B] px-3.5 py-2 text-sm text-[#F8F5EE]"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs text-[#94A3B8]">To</label>
            <input
              value={recipient}
              onChange={(e) => setRecipient(e.target.value)}
              required
              className="w-full rounded-xl border border-[#24345A] bg-[#0B132B] px-3.5 py-2 text-sm text-[#F8F5EE]"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs text-[#94A3B8]">Subject</label>
          <input
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            required
            className="w-full rounded-xl border border-[#24345A] bg-[#0B132B] px-3.5 py-2 text-sm text-[#F8F5EE]"
          />
        </div>

        <div>
          <label className="mb-1 block text-xs text-[#94A3B8]">Message</label>
          <textarea
            rows={5}
            value={body}
            onChange={(e) => setBody(e.target.value)}
            required
            className="w-full rounded-xl border border-[#24345A] bg-[#0B132B] px-3.5 py-2 text-sm text-[#F8F5EE]"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="inline-flex items-center gap-1.5 text-xs text-[#94A3B8]">
            <ShieldCheck className="h-4 w-4 text-[#34D399]" />
            Server blocks direct sends without an approved request
          </span>
          <button
            type="submit"
            disabled={submitting}
            className="inline-flex items-center gap-2 rounded-xl bg-[#D4AF37] px-5 py-2.5 text-sm font-bold text-[#0B132B] hover:bg-[#E3C152] disabled:opacity-60 cursor-pointer"
          >
            <Send className="h-4 w-4" />
            Request Approval to Send
          </button>
        </div>
      </form>

      {pending && (
        <div className="rounded-2xl border border-[#D4AF37]/50 bg-[#14224A] p-5 space-y-3">
          <p className="text-sm font-bold text-[#F3D26B]">
            Pending Server Approval ({pending.approval_id.slice(0, 8)}…)
          </p>
          <p className="text-xs text-[#CBD5E1]">
            Action: <strong>send_email</strong> to <strong>{String(pending.arguments.recipient)}</strong>
          </p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => handleDecision('approved')}
              disabled={submitting}
              className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-[#062317] cursor-pointer"
            >
              <Check className="h-4 w-4" /> Approve &amp; Send
            </button>
            <button
              type="button"
              onClick={() => handleDecision('rejected')}
              disabled={submitting}
              className="inline-flex items-center gap-1.5 rounded-xl border border-red-500/40 bg-red-500/15 px-4 py-2 text-xs font-bold text-red-200 cursor-pointer"
            >
              <X className="h-4 w-4" /> Reject
            </button>
          </div>
        </div>
      )}

      {statusMsg && <p className="text-sm text-[#34D399]">{statusMsg}</p>}
    </div>
  )
}
