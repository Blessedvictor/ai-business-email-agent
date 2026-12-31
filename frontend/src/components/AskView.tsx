import { useState } from 'react'
import { Search } from 'lucide-react'
import { api } from '../api'
import type { SemanticHit } from '../types'

const SAMPLE_QUERIES = [
  'Who has not paid or has an overdue invoice?',
  'Unhappy customers waiting for delivery or refund',
  'Wholesale pricing or bulk order quotation',
  'Meeting or call requests',
]

export function AskView({ onOpenEmail }: { onOpenEmail: (id: number) => void }) {
  const [query, setQuery] = useState(SAMPLE_QUERIES[0])
  const [hits, setHits] = useState<SemanticHit[]>([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  const runSearch = async (q: string) => {
    if (q.trim().length < 2) return
    setQuery(q)
    setLoading(true)
    try {
      const res = await api.semanticSearch(q.trim(), 8)
      setHits(res.results)
      setSearched(true)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-bold text-[#F8F5EE]">Ask Your Inbox</h2>
        <p className="text-sm text-[#94A3B8]">
          Search in plain English using local <code>BAAI/bge-small-en-v1.5</code> semantic embeddings.
        </p>
      </div>

      <div className="rounded-2xl border border-[#24345A] bg-[#111C3A] p-5 space-y-4">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            runSearch(query)
          }}
          className="flex flex-col gap-3 sm:flex-row"
        >
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-[#94A3B8]" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask anything about your emails..."
              className="w-full rounded-xl border border-[#24345A] bg-[#0B132B] py-2.5 pl-10 pr-4 text-sm text-[#F8F5EE] focus:border-[#D4AF37] focus:outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-[#D4AF37] px-5 py-2.5 text-sm font-bold text-[#0B132B] hover:bg-[#E3C152] disabled:opacity-60 cursor-pointer"
          >
            {loading ? 'Searching...' : 'Search'}
          </button>
        </form>

        <div className="flex flex-wrap gap-2">
          {SAMPLE_QUERIES.map((sq) => (
            <button
              key={sq}
              type="button"
              onClick={() => runSearch(sq)}
              className="rounded-full border border-[#24345A] bg-[#0B132B] px-3 py-1 text-xs text-[#CBD5E1] hover:border-[#D4AF37] cursor-pointer"
            >
              {sq}
            </button>
          ))}
        </div>
      </div>

      {searched && (
        <div className="space-y-3">
          <p className="text-xs text-[#94A3B8]">
            {hits.length} ranked result{hits.length === 1 ? '' : 's'} for &ldquo;{query}&rdquo;
          </p>
          {hits.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-[#24345A] p-6 text-sm text-[#94A3B8]">
              No indexed emails matched. Make sure Demo Mode is loaded.
            </div>
          ) : (
            hits.map((hit) => {
              const strength = Math.max(0, Math.min(100, Math.round((1 - hit.distance) * 100)))
              return (
                <button
                  key={hit.email.id}
                  type="button"
                  onClick={() => onOpenEmail(hit.email.id)}
                  className="w-full rounded-2xl border border-[#24345A] bg-[#111C3A] p-4 text-left transition hover:border-[#D4AF37]/60 cursor-pointer"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-bold text-[#F8F5EE]">{hit.email.subject}</span>
                    <span className="rounded-full bg-[#D4AF37]/15 px-3 py-0.5 text-xs font-bold text-[#F3D26B]">
                      {strength}% match
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-[#94A3B8]">From: {hit.email.sender}</p>
                  <p className="mt-2 line-clamp-2 text-sm text-[#CBD5E1]">{hit.email.body}</p>
                </button>
              )
            })
          )}
        </div>
      )}
    </div>
  )
}
