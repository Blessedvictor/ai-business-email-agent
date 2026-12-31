export interface ActionItem {
  text: string
  done: boolean
}

export interface EmailAnalysis {
  id: number
  email_id: number
  intent: string
  category: string
  sentiment: 'positive' | 'negative' | 'neutral' | 'mixed' | string
  urgency: 'critical' | 'high' | 'normal' | 'low' | string
  requires_response: boolean
  confidence: number
  summary: string
  key_points: string[]
  action_items: ActionItem[]
  extracted_entities: {
    email_addresses?: string[]
    amounts?: string[]
    urls?: string[]
    date_mentions?: string[]
    analysis_method?: string
    injection_detected?: boolean
    [key: string]: unknown
  }
  analyzed_at: string
}

export interface EmailRecord {
  id: number
  sender: string
  recipient: string
  subject: string
  body: string
  direction: string
  is_read: boolean
  received_at: string
  analysis: EmailAnalysis | null
}

export interface BriefingEntry {
  email_id: number
  sender: string
  subject: string
  is_read: boolean
  received_at: string
  intent: string
  category: string
  urgency: string
  sentiment: string
  requires_response: boolean
  injection_detected: boolean
  why: string
  next_step: string
}

export interface BriefingResponse {
  analysis_mode: 'rules' | 'llm' | string
  counts: {
    total: number
    urgent: number
    today: number
    later: number
    unread: number
  }
  urgent: BriefingEntry[]
  today: BriefingEntry[]
  later: BriefingEntry[]
}

export interface SemanticHit {
  email: EmailRecord
  distance: number
}

export interface ApprovalRecord {
  id: number
  approval_id: string
  action: string
  arguments: Record<string, unknown>
  status: 'pending' | 'approved' | 'rejected'
  result?: Record<string, unknown> | null
  created_at: string
  decided_at?: string | null
}

export interface DemoStatus {
  emails_count: number
  analyzed_count: number
  pending_approvals: number
  analysis_mode: 'rules' | 'llm' | string
  llm_configured: boolean
}
