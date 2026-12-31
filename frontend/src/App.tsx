import { useCallback, useEffect, useState } from 'react'
import {
  CalendarCheck,
  Inbox,
  MailPlus,
  RotateCcw,
  Search,
  ShieldAlert,
  Sparkles,
} from 'lucide-react'
import { api } from './api'
import { AskView } from './components/AskView'
import { ComposeView } from './components/ComposeView'
import { EmailView } from './components/EmailView'
import { InboxView } from './components/InboxView'
import { ParticleHero } from './components/ParticleHero'
import { TodayView } from './components/TodayView'
import type { ApprovalRecord, BriefingResponse, DemoStatus, EmailRecord } from './types'

type Tab = 'landing' | 'today' | 'inbox' | 'email' | 'ask' | 'compose'

export function App() {
  const [tab, setTab] = useState<Tab>('landing')
  const [demoStatus, setDemoStatus] = useState<DemoStatus | null>(null)
  const [briefing, setBriefing] = useState<BriefingResponse | null>(null)
  const [emails, setEmails] = useState<EmailRecord[]>([])
  const [selectedEmail, setSelectedEmail] = useState<EmailRecord | null>(null)
  const [pendingDelete, setPendingDelete] = useState<ApprovalRecord | null>(null)
  const [loadingDemo, setLoadingDemo] = useState(false)
  const [replyDraft, setReplyDraft] = useState<{
    recipient: string
    subject: string
    body: string
  } | null>(null)

  const refreshAll = useCallback(async () => {
    const [status, b, list] = await Promise.all([
      api.demoStatus(),
      api.briefingToday(),
      api.listEmails(false),
    ])
    setDemoStatus(status)
    setBriefing(b)
    setEmails(list)
    setSelectedEmail((prev) => (prev ? list.find((e) => e.id === prev.id) ?? null : null))
  }, [])

  useEffect(() => {
    refreshAll()
  }, [refreshAll])

  const handleTryDemo = async () => {
    setLoadingDemo(true)
    try {
      await api.loadDemo()
      await refreshAll()
      setTab('today')
    } finally {
      setLoadingDemo(false)
    }
  }

  const handleResetDemo = async () => {
    setLoadingDemo(true)
    try {
      await api.resetDemo()
      await refreshAll()
      setTab('today')
    } finally {
      setLoadingDemo(false)
    }
  }

  const openEmail = async (id: number) => {
    const email = await api.getEmail(id)
    setSelectedEmail(email)
    setTab('email')
  }

  const handleToggleRead = async (id: number, read: boolean) => {
    await api.markRead(id, read)
    await refreshAll()
  }

  const handleAnalyze = async (id: number) => {
    await api.analyzeEmail(id)
    await refreshAll()
    const fresh = await api.getEmail(id)
    setSelectedEmail(fresh)
  }

  const handleToggleActionItem = async (emailId: number, index: number, done: boolean) => {
    await api.toggleActionItem(emailId, index, done)
    await refreshAll()
    const fresh = await api.getEmail(emailId)
    setSelectedEmail(fresh)
  }

  const handleRequestDelete = async (email: EmailRecord) => {
    const approval = await api.requestApproval('delete_email', {
      email_id: email.id,
      subject: email.subject,
      sender: email.sender,
    })
    setPendingDelete(approval)
  }

  const handleConfirmDelete = async (decision: 'approved' | 'rejected') => {
    if (!pendingDelete) return
    await api.decideApproval(pendingDelete.approval_id, decision)
    setPendingDelete(null)
    await refreshAll()
  }

  const navItems: { id: Tab; label: string; icon: React.ReactNode }[] = [
    { id: 'landing', label: 'Home', icon: <Sparkles className="h-4 w-4" /> },
    { id: 'today', label: 'Today', icon: <CalendarCheck className="h-4 w-4" /> },
    { id: 'inbox', label: 'Inbox', icon: <Inbox className="h-4 w-4" /> },
    { id: 'ask', label: 'Ask', icon: <Search className="h-4 w-4" /> },
    { id: 'compose', label: 'Compose', icon: <MailPlus className="h-4 w-4" /> },
  ]

  return (
    <div className="min-h-screen bg-[#0B132B] text-[#F8F5EE]">
      <header className="sticky top-0 z-20 border-b border-[#24345A] bg-[#0B132B]/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <button
            type="button"
            onClick={() => setTab('landing')}
            className="flex items-center gap-2.5 text-left cursor-pointer"
          >
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#D4AF37] font-black text-[#0B132B]">
              OM
            </div>
            <div>
              <p className="text-sm font-bold leading-tight text-[#F8F5EE]">OgaMail</p>
              <p className="text-[11px] text-[#94A3B8]">AI Business Email Agent</p>
            </div>
          </button>

          <nav className="flex flex-wrap items-center gap-1.5" aria-label="Primary navigation">
            {navItems.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setTab(item.id)}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                  tab === item.id
                    ? 'bg-[#D4AF37] text-[#0B132B]'
                    : 'text-[#CBD5E1] hover:bg-[#162347]'
                }`}
              >
                {item.icon}
                {item.label}
              </button>
            ))}
          </nav>

          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full border border-[#24345A] bg-[#111C3A] px-2.5 py-1 text-[11px] font-medium text-[#F3D26B]">
              {demoStatus?.analysis_mode === 'llm'
                ? 'LLM Mode'
                : 'Rules-Based Fallback (No LLM Key)'}
            </span>
            <button
              type="button"
              onClick={handleResetDemo}
              disabled={loadingDemo}
              className="inline-flex items-center gap-1 rounded-xl border border-[#24345A] bg-[#111C3A] px-3 py-1.5 text-xs font-semibold text-[#CBD5E1] hover:border-[#D4AF37] cursor-pointer"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reset Demo
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-6 px-4 py-6">
        {pendingDelete && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-red-500/40 bg-red-500/10 p-4">
            <div className="flex items-center gap-2.5 text-sm text-red-200">
              <ShieldAlert className="h-5 w-5 text-red-400" />
              <span>
                Approve deleting{' '}
                <strong>&ldquo;{String(pendingDelete.arguments.subject || '')}&rdquo;</strong>?
              </span>
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => handleConfirmDelete('approved')}
                className="rounded-xl bg-red-500 px-3.5 py-1.5 text-xs font-bold text-white cursor-pointer"
              >
                Approve Delete
              </button>
              <button
                type="button"
                onClick={() => handleConfirmDelete('rejected')}
                className="rounded-xl border border-[#24345A] bg-[#111C3A] px-3.5 py-1.5 text-xs font-semibold text-[#CBD5E1] cursor-pointer"
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {tab === 'landing' && (
          <div className="space-y-6">
            <ParticleHero onTryDemo={handleTryDemo} loadingDemo={loadingDemo} />
            <div className="grid gap-4 sm:grid-cols-3">
              {[
                {
                  title: 'Today Briefing',
                  desc: 'See overdue invoices, urgent complaints, and deadlines first.',
                  action: () => setTab('today'),
                },
                {
                  title: 'Smart Inbox',
                  desc: 'Urgency, category, and sentiment chips on every email.',
                  action: () => setTab('inbox'),
                },
                {
                  title: 'Ask in Plain English',
                  desc: 'Find emails by meaning — even without exact keywords.',
                  action: () => setTab('ask'),
                },
              ].map((card) => (
                <button
                  key={card.title}
                  type="button"
                  onClick={card.action}
                  className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-5 text-left transition hover:border-[#D4AF37]/60 cursor-pointer"
                >
                  <h3 className="font-bold text-[#F8F5EE]">{card.title}</h3>
                  <p className="mt-1 text-sm text-[#94A3B8]">{card.desc}</p>
                </button>
              ))}
            </div>
          </div>
        )}

        {tab === 'today' && (
          <TodayView
            briefing={briefing}
            onOpenEmail={openEmail}
            onRefresh={refreshAll}
          />
        )}

        {tab === 'inbox' && (
          <InboxView
            emails={emails}
            onOpenEmail={openEmail}
            onToggleRead={handleToggleRead}
            onRequestDelete={handleRequestDelete}
          />
        )}

        {tab === 'email' && (
          <EmailView
            email={selectedEmail}
            onBack={() => setTab('inbox')}
            onAnalyze={handleAnalyze}
            onToggleActionItem={handleToggleActionItem}
            onReplyDraft={(e) => {
              setReplyDraft({
                recipient: e.sender,
                subject: `Re: ${e.subject}`,
                body: `Hello,\n\nThank you for your email regarding "${e.subject}". We are reviewing this now and will follow up shortly.\n\nBest regards,\nLagos Trade`,
              })
              setTab('compose')
            }}
          />
        )}

        {tab === 'ask' && <AskView onOpenEmail={openEmail} />}

        {tab === 'compose' && (
          <ComposeView
            initialRecipient={replyDraft?.recipient}
            initialSubject={replyDraft?.subject}
            initialBody={replyDraft?.body}
            onSent={refreshAll}
          />
        )}
      </main>
    </div>
  )
}

export default App
