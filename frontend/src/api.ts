import type {
  ApprovalRecord,
  BriefingResponse,
  DemoStatus,
  EmailAnalysis,
  EmailRecord,
  SemanticHit,
} from './types'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const err = new Error(
      typeof data?.detail === 'string'
        ? data.detail
        : data?.detail?.message || `Request failed (${res.status})`,
    ) as Error & { status?: number; detail?: unknown }
    err.status = res.status
    err.detail = data?.detail
    throw err
  }
  return data as T
}

export const api = {
  demoStatus: () => request<DemoStatus>('/api/v1/demo/status'),
  loadDemo: () => request<{ status: string; emails_count: number }>('/api/v1/demo/load', { method: 'POST' }),
  resetDemo: () => request<{ status: string; emails_count: number }>('/api/v1/demo/reset', { method: 'POST' }),
  briefingToday: () => request<BriefingResponse>('/api/v1/briefing/today'),
  listEmails: (unreadOnly = false) =>
    request<EmailRecord[]>(unreadOnly ? '/api/v1/emails/unread' : '/api/v1/emails'),
  getEmail: (id: number) => request<EmailRecord>(`/api/v1/emails/${id}`),
  markRead: (id: number, read: boolean) =>
    request(`/api/v1/emails/${id}/${read ? 'read' : 'unread'}`, { method: 'PATCH' }),
  analyzeEmail: (id: number) =>
    request<EmailAnalysis>(`/api/v1/intelligence/emails/${id}/analyze`, { method: 'POST' }),
  toggleActionItem: (emailId: number, index: number, done: boolean) =>
    request<EmailAnalysis>(`/api/v1/intelligence/emails/${emailId}/action-items/${index}`, {
      method: 'PATCH',
      body: JSON.stringify({ done }),
    }),
  semanticSearch: (q: string, limit = 8) =>
    request<{ query: string; count: number; results: SemanticHit[] }>(
      `/api/v1/semantic-search/search?q=${encodeURIComponent(q)}&limit=${limit}`,
    ),
  indexAll: () => request('/api/v1/semantic-search/index-all', { method: 'POST' }),
  requestApproval: (action: string, argumentsObj: Record<string, unknown>) =>
    request<ApprovalRecord>('/api/v1/approvals/request', {
      method: 'POST',
      body: JSON.stringify({ action, arguments: argumentsObj }),
    }),
  listApprovals: (status?: string) =>
    request<ApprovalRecord[]>(status ? `/api/v1/approvals?status=${status}` : '/api/v1/approvals'),
  decideApproval: (
    approvalId: string,
    decision: 'approved' | 'rejected',
    editedArguments?: Record<string, unknown>,
  ) =>
    request<ApprovalRecord>(`/api/v1/approvals/${approvalId}/decide`, {
      method: 'POST',
      body: JSON.stringify({ decision, edited_arguments: editedArguments ?? null }),
    }),
}
