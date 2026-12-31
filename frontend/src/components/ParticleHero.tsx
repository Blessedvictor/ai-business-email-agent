import { useEffect, useRef } from 'react'
import { motion, useReducedMotion } from 'motion/react'
import { ArrowRight, ShieldCheck, Sparkles } from 'lucide-react'

interface Particle {
  x: number
  y: number
  vx: number
  vy: number
  tx: number
  ty: number
  bucket: 0 | 1 | 2
  size: number
}

const BUCKET_COLORS = ['#F87171', '#FBBF24', '#60A5FA'] // Urgent, Today, Later

export function ParticleHero({
  onTryDemo,
  loadingDemo,
}: {
  onTryDemo: () => void
  loadingDemo: boolean
}) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const mouseRef = useRef<{ x: number; y: number; active: boolean }>({
    x: 0,
    y: 0,
    active: false,
  })
  const prefersReducedMotion = useReducedMotion()

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    let animId = 0
    let startTime = performance.now()

    const resize = () => {
      const rect = canvas.getBoundingClientRect()
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      canvas.width = rect.width * dpr
      canvas.height = rect.height * dpr
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const rect = canvas.getBoundingClientRect()
    const w = rect.width || 640
    const h = rect.height || 320

    const targets = [
      { x: w * 0.22, y: h * 0.72 }, // Urgent
      { x: w * 0.5, y: h * 0.72 }, // Today
      { x: w * 0.78, y: h * 0.72 }, // Later
    ]

    const particles: Particle[] = Array.from({ length: 42 }, (_, i) => {
      const bucket = (i % 3) as 0 | 1 | 2
      const angle = (i / 42) * Math.PI * 2
      const radius = 14 + (i % 4) * 9
      return {
        x: Math.random() * w,
        y: Math.random() * h * 0.55,
        vx: (Math.random() - 0.5) * 1.4,
        vy: (Math.random() - 0.5) * 1.4,
        tx: targets[bucket].x + Math.cos(angle) * radius,
        ty: targets[bucket].y + Math.sin(angle) * radius * 0.65,
        bucket,
        size: 5 + (i % 3) * 2,
      }
    })

    const drawFrame = (now: number) => {
      const r = canvas.getBoundingClientRect()
      const cw = r.width || 640
      const ch = r.height || 320
      ctx.clearRect(0, 0, cw, ch)

      const elapsed = (now - startTime) / 1000
      const settleStrength = prefersReducedMotion ? 1 : Math.min(1, Math.max(0, (elapsed - 0.6) / 2.2))

      // Bucket labels
      const labels = ['Urgent', 'Today', 'Later']
      labels.forEach((label, idx) => {
        const bx = cw * (idx === 0 ? 0.22 : idx === 1 ? 0.5 : 0.78)
        const by = ch * 0.72
        ctx.save()
        ctx.strokeStyle = 'rgba(212, 175, 55, 0.28)'
        ctx.fillStyle = 'rgba(15, 23, 42, 0.65)'
        ctx.beginPath()
        ctx.roundRect(bx - 52, by - 30, 104, 60, 12)
        ctx.fill()
        ctx.stroke()

        ctx.fillStyle = BUCKET_COLORS[idx]
        ctx.font = '600 12px system-ui, sans-serif'
        ctx.textAlign = 'center'
        ctx.fillText(label, bx, by + 44)
        ctx.restore()
      })

      for (const p of particles) {
        if (!prefersReducedMotion) {
          if (mouseRef.current.active) {
            const dx = p.x - mouseRef.current.x
            const dy = p.y - mouseRef.current.y
            const dist = Math.hypot(dx, dy)
            if (dist < 110 && dist > 1) {
              const force = (110 - dist) / 110
              p.vx += (dx / dist) * force * 1.4
              p.vy += (dy / dist) * force * 1.4
            }
          }
          p.vx += (p.tx - p.x) * 0.03 * settleStrength
          p.vy += (p.ty - p.y) * 0.03 * settleStrength
          p.vx *= 0.88
          p.vy *= 0.88
          p.x += p.vx
          p.y += p.vy
        } else {
          p.x = p.tx
          p.y = p.ty
        }

        // Draw mini envelope particle
        ctx.save()
        ctx.translate(p.x, p.y)
        ctx.fillStyle = BUCKET_COLORS[p.bucket]
        ctx.globalAlpha = 0.88
        ctx.fillRect(-p.size, -p.size * 0.65, p.size * 2, p.size * 1.3)
        ctx.strokeStyle = '#0B132B'
        ctx.lineWidth = 1
        ctx.beginPath()
        ctx.moveTo(-p.size, -p.size * 0.65)
        ctx.lineTo(0, 0.15 * p.size)
        ctx.lineTo(p.size, -p.size * 0.65)
        ctx.stroke()
        ctx.restore()
      }

      if (!prefersReducedMotion) {
        animId = requestAnimationFrame(drawFrame)
      }
    }

    animId = requestAnimationFrame(drawFrame)
    return () => {
      cancelAnimationFrame(animId)
      window.removeEventListener('resize', resize)
    }
  }, [prefersReducedMotion])

  return (
    <section className="relative overflow-hidden rounded-3xl border border-[#24345A] bg-gradient-to-br from-[#0F1B3D] via-[#0B132B] to-[#121D3B] p-6 sm:p-10 shadow-2xl">
      <div className="grid gap-8 lg:grid-cols-2 lg:items-center">
        <motion.div
          initial={prefersReducedMotion ? false : { opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          className="space-y-5"
        >
          <span className="inline-flex items-center gap-2 rounded-full border border-[#D4AF37]/40 bg-[#D4AF37]/10 px-3.5 py-1 text-xs font-semibold text-[#F3D26B]">
            <Sparkles className="h-3.5 w-3.5" />
            Built for busy business owners — zero missed money, clients, or deadlines
          </span>

          <h1 className="text-3xl font-bold tracking-tight text-[#F8F5EE] sm:text-5xl">
            Never miss the email that matters.
          </h1>

          <p className="max-w-xl text-base leading-relaxed text-[#CBD5E1]">
            Your inbox sorted into <strong className="text-[#F8F5EE]">Urgent</strong>,{' '}
            <strong className="text-[#F8F5EE]">Today</strong>, and{' '}
            <strong className="text-[#F8F5EE]">Later</strong> — with plain-English summaries,
            tickable action items, meaning-based search, and human approval before anything leaves your outbox.
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="button"
              onClick={onTryDemo}
              disabled={loadingDemo}
              className="inline-flex items-center gap-2 rounded-xl bg-[#D4AF37] px-5 py-3 text-sm font-bold text-[#0B132B] shadow-lg transition hover:bg-[#E3C152] disabled:opacity-60 cursor-pointer"
            >
              {loadingDemo ? 'Loading 15 Demo Emails...' : 'Try the demo'}
              <ArrowRight className="h-4 w-4" />
            </button>
            <span className="inline-flex items-center gap-1.5 text-xs text-[#94A3B8]">
              <ShieldCheck className="h-4 w-4 text-[#34D399]" />
              Server-enforced approval on send &amp; delete
            </span>
          </div>
        </motion.div>

        <div className="relative rounded-2xl border border-[#24345A] bg-[#080E20]/80 p-3">
          <canvas
            ref={canvasRef}
            onMouseMove={(e) => {
              const r = e.currentTarget.getBoundingClientRect()
              mouseRef.current = { x: e.clientX - r.left, y: e.clientY - r.top, active: true }
            }}
            onMouseLeave={() => {
              mouseRef.current.active = false
            }}
            aria-label="Interactive email triage animation"
            className="h-64 w-full rounded-xl sm:h-72"
          />
          <p className="mt-2 text-center text-xs text-[#94A3B8]">
            Move your cursor across the canvas — scattered emails settle into Urgent, Today, and Later.
          </p>
        </div>
      </div>
    </section>
  )
}
