import { AlertTriangle, CalendarClock, CheckCircle2, Clock, ShieldAlert } from 'lucide-react'
import { motion, useReducedMotion } from 'motion/react'
import type { BriefingEntry, BriefingResponse } from '../types'

function BriefingSection({
  title,
  subtitle,
  items,
  accentClass,
  icon,
  onOpenEmail,
}: {
  title: string
  subtitle: string
  items: BriefingEntry[]
  accentClass: string
  icon: React.ReactNode
  onOpenEmail: (emailId: number) => void
}) {
  const prefersReduced = useReducedMotion()

  return (
    <div className="rounded-2xl border border-[#24345A] bg-[#111C3A]/80 p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          {icon}
          <div>
            <h3 className="text-base font-bold text-[#F8F5EE]">{title}</h3>
            <p className="text-xs text-[#94A3B8]">{subtitle}</p>
          </div>
        </div>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${accentClass}`}>
          {items.length}
        </span>
      </div>

      {items.length === 0 ? (
        <p className="rounded-xl border border-dashed border-[#24345A] p-4 text-sm text-[#94A3B8]">
          Nothing in this bucket right now.
        </p>
      ) : (
        <div className="space-y-3">
          {items.map((item, idx) => (
            <motion.button
              key={item.email_id}
              type="button"
              onClick={() => onOpenEmail(item.email_id)}
              initial={prefersReduced ? false : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: Math.min(idx * 0.04, 0.2) }}
              className="w-full rounded-xl border border-[#24345A] bg-[#0B132B]/90 p-4 text-left transition hover:border-[#D4AF37]/60 cursor-pointer"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <p className="font-semibold text-[#F8F5EE]">{item.subject}</p>
                <div className="flex flex-wrap gap-1.5">
                  {item.injection_detected && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-red-500/20 px-2 py-0.5 text-[11px] font-semibold text-red-300">
                      <ShieldAlert className="h-3 w-3" />
                      Prompt Injection Blocked
                    </span>
                  )}
                  <span className="rounded-full bg-[#1E2E52] px-2 py-0.5 text-[11px] font-medium text-[#CBD5E1]">
                    {item.intent.replace('_', ' ')}
                  </span>
                </div>
              </div>
              <p className="mt-1 text-xs text-[#94A3B8]">From: {item.sender}</p>
              <p className="mt-2 text-sm text-[#E2E8F0]">
                <span className="font-semibold text-[#F3D26B]">Why: </span>
                {item.why}
              </p>
              <p className="mt-1 text-sm text-[#34D399]">
                <span className="font-semibold">Next step: </span>
                {item.next_step}
              </p>
            </motion.button>
          ))}
        </div>
      )}
    </div>
  )
}

export function TodayView({
  briefing,
  onOpenEmail,
  onRefresh,
}: {
  briefing: BriefingResponse | null
  onOpenEmail: (emailId: number) => void
  onRefresh: () => void
}) {
  if (!briefing) {
    return (
      <div className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-8 text-center text-[#94A3B8]">
        Loading your daily briefing...
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-[#F8F5EE]">Today&apos;s Briefing</h2>
          <p className="text-sm text-[#94A3B8]">
            What needs your attention, why it matters, and your clearest next move.
          </p>
        </div>
        <button
          type="button"
          onClick={onRefresh}
          className="rounded-xl border border-[#2E406E] bg-[#162347] px-4 py-2 text-xs font-semibold text-[#F8F5EE] hover:border-[#D4AF37] cursor-pointer"
        >
          Refresh Briefing
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: 'Total Emails', value: briefing.counts.total, color: 'text-[#F8F5EE]' },
          { label: 'Urgent', value: briefing.counts.urgent, color: 'text-red-400' },
          { label: 'Today', value: briefing.counts.today, color: 'text-[#F3D26B]' },
          { label: 'Unread', value: briefing.counts.unread, color: 'text-sky-400' },
        ].map((stat) => (
          <div
            key={stat.label}
            className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-4"
          >
            <p className="text-xs text-[#94A3B8]">{stat.label}</p>
            <p className={`mt-1 text-2xl font-bold ${stat.color}`}>{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <BriefingSection
          title="Urgent"
          subtitle="Handle now — money, clients, or alerts"
          items={briefing.urgent}
          accentClass="bg-red-500/20 text-red-300"
          icon={<AlertTriangle className="h-5 w-5 text-red-400" />}
          onOpenEmail={onOpenEmail}
        />
        <BriefingSection
          title="Today"
          subtitle="Needs a reply or decision today"
          items={briefing.today}
          accentClass="bg-amber-500/20 text-amber-300"
          icon={<CalendarClock className="h-5 w-5 text-[#F3D26B]" />}
          onOpenEmail={onOpenEmail}
        />
        <BriefingSection
          title="Later"
          subtitle="Low urgency, FYIs, or promotions"
          items={briefing.later}
          accentClass="bg-sky-500/20 text-sky-300"
          icon={<Clock className="h-5 w-5 text-sky-400" />}
          onOpenEmail={onOpenEmail}
        />
      </div>

      {briefing.counts.total === 0 && (
        <div className="flex items-center gap-3 rounded-2xl border border-[#24345A] bg-[#111C3A] p-5 text-sm text-[#CBD5E1]">
          <CheckCircle2 className="h-5 w-5 text-[#34D399]" />
          Your inbox is empty. Click <strong className="text-[#F3D26B]">Load 15 Demo Emails</strong> in the top bar to populate realistic business scenarios.
        </div>
      )}
    </div>
  )
}
