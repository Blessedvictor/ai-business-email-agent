import { ArrowLeft, CheckSquare, ShieldAlert, Sparkles, Square } from 'lucide-react'
import type { EmailRecord } from '../types'

export function EmailView({
  email,
  onBack,
  onAnalyze,
  onToggleActionItem,
  onReplyDraft,
}: {
  email: EmailRecord | null
  onBack: () => void
  onAnalyze: (id: number) => void
  onToggleActionItem: (emailId: number, index: number, done: boolean) => void
  onReplyDraft: (email: EmailRecord) => void
}) {
  if (!email) {
    return (
      <div className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-8 text-center text-[#94A3B8]">
        Select an email from Today or Inbox to inspect it.
      </div>
    )
  }

  const analysis = email.analysis
  const entities = analysis?.extracted_entities || {}
  const injectionDetected = Boolean(entities.injection_detected)

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex items-center gap-2 rounded-xl border border-[#24345A] bg-[#111C3A] px-3.5 py-2 text-xs font-semibold text-[#F8F5EE] hover:border-[#D4AF37] cursor-pointer"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </button>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => onAnalyze(email.id)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#D4AF37]/50 bg-[#D4AF37]/10 px-3.5 py-2 text-xs font-semibold text-[#F3D26B] cursor-pointer"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Re-run Intelligence
          </button>
          <button
            type="button"
            onClick={() => onReplyDraft(email)}
            className="rounded-xl bg-[#D4AF37] px-4 py-2 text-xs font-bold text-[#0B132B] hover:bg-[#E3C152] cursor-pointer"
          >
            Draft Reply (With Approval)
          </button>
        </div>
      </div>

      {injectionDetected && (
        <div className="flex items-start gap-3 rounded-2xl border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-200">
          <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-red-400" />
          <div>
            <p className="font-bold">Prompt-Injection Attempt Detected &amp; Neutralized</p>
            <p className="text-xs text-red-200/80">
              Email content is treated strictly as untrusted plain text. Instructions inside the body cannot trigger tools or override agent rules.
            </p>
          </div>
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-[1.2fr_1fr]">
        {/* Untrusted Plain-Text Reader */}
        <article className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-6">
          <h2 className="text-xl font-bold text-[#F8F5EE]">{email.subject}</h2>
          <div className="mt-2 space-y-1 border-b border-[#24345A] pb-4 text-xs text-[#94A3B8]">
            <p>
              <strong className="text-[#CBD5E1]">From:</strong> {email.sender}
            </p>
            <p>
              <strong className="text-[#CBD5E1]">To:</strong> {email.recipient}
            </p>
            <p>
              <strong className="text-[#CBD5E1]">Received:</strong>{' '}
              {new Date(email.received_at).toLocaleString()}
            </p>
          </div>
          {/* Rendered strictly as plain text via React text interpolation (no dangerouslySetInnerHTML) */}
          <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-[#E2E8F0]">
            {email.body}
          </p>
        </article>

        {/* Intelligence Panel */}
        <aside className="space-y-4 rounded-2xl border border-[#24345A] bg-[#111C3A] p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-[#F8F5EE]">Email Intelligence</h3>
            <span className="rounded-full bg-[#1E2E52] px-2.5 py-0.5 text-[11px] font-semibold text-[#F3D26B]">
              {String(entities.analysis_method || 'rules').toUpperCase()} MODE
            </span>
          </div>

          {!analysis ? (
            <p className="text-sm text-[#94A3B8]">
              Not analyzed yet. Click <strong>Re-run Intelligence</strong> above.
            </p>
          ) : (
            <div className="space-y-4">
              <div className="flex flex-wrap gap-2">
                <span className="rounded-full bg-sky-500/20 px-3 py-1 text-xs font-semibold text-sky-300">
                  Intent: {analysis.intent.replace('_', ' ')}
                </span>
                <span className="rounded-full bg-amber-500/20 px-3 py-1 text-xs font-semibold text-amber-300">
                  Urgency: {analysis.urgency}
                </span>
                <span className="rounded-full bg-[#1E2E52] px-3 py-1 text-xs font-semibold text-[#CBD5E1]">
                  Sentiment: {analysis.sentiment}
                </span>
                <span className="rounded-full bg-emerald-500/20 px-3 py-1 text-xs font-semibold text-emerald-300">
                  Confidence: {Math.round(analysis.confidence * 100)}%
                </span>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">
                  Summary
                </h4>
                <p className="mt-1 text-sm text-[#E2E8F0]">{analysis.summary}</p>
              </div>

              {analysis.key_points.length > 0 && (
                <div>
                  <h4 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">
                    Key Points
                  </h4>
                  <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-[#CBD5E1]">
                    {analysis.key_points.map((pt, i) => (
                      <li key={i}>{pt}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">
                  Action Items (Tickable)
                </h4>
                {analysis.action_items.length === 0 ? (
                  <p className="mt-1 text-xs text-[#94A3B8]">No action items extracted.</p>
                ) : (
                  <div className="mt-2 space-y-2">
                    {analysis.action_items.map((item, idx) => (
                      <button
                        key={idx}
                        type="button"
                        onClick={() => onToggleActionItem(email.id, idx, !item.done)}
                        className="flex w-full items-center gap-2.5 rounded-xl border border-[#24345A] bg-[#0B132B] px-3 py-2 text-left text-sm transition hover:border-[#D4AF37] cursor-pointer"
                      >
                        {item.done ? (
                          <CheckSquare className="h-4 w-4 shrink-0 text-[#34D399]" />
                        ) : (
                          <Square className="h-4 w-4 shrink-0 text-[#94A3B8]" />
                        )}
                        <span className={item.done ? 'line-through text-[#94A3B8]' : 'text-[#F8F5EE]'}>
                          {item.text}
                        </span>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">
                  Extracted Entities
                </h4>
                <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
                  <div className="rounded-xl bg-[#0B132B] p-2.5">
                    <p className="text-[#94A3B8]">Amounts</p>
                    <p className="mt-0.5 font-semibold text-[#F3D26B]">
                      {entities.amounts?.length ? entities.amounts.join(', ') : 'None'}
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0B132B] p-2.5">
                    <p className="text-[#94A3B8]">Dates</p>
                    <p className="mt-0.5 font-semibold text-[#E2E8F0]">
                      {entities.date_mentions?.length ? entities.date_mentions.join(', ') : 'None'}
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#0B132B] p-2.5 col-span-2">
                    <p className="text-[#94A3B8]">Email Addresses</p>
                    <p className="mt-0.5 font-semibold text-[#E2E8F0]">
                      {entities.email_addresses?.length
                        ? entities.email_addresses.join(', ')
                        : 'None'}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </aside>
      </div>
    </div>
  )
}
