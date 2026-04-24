export type AgentType = 'chat' | 'form'

export interface AgentMeta {
  slug: string
  name: string
  type: AgentType
  icon: string
  description: string
  category: 'sourcing' | 'underwriting' | 'portfolio'
}

export const AGENTS: AgentMeta[] = [
  { slug: 'deal-sourcer', name: 'Deal Sourcer', type: 'chat', icon: '🔍', description: 'Filter 100 leads to 3 deals/week', category: 'sourcing' },
  { slug: 'market-analyst', name: 'Market Analyst', type: 'chat', icon: '📈', description: 'Rent trends, cap rates, submarket data', category: 'sourcing' },
  { slug: 'financial-analyst', name: 'Financial Analyst', type: 'form', icon: '📊', description: 'CoC, DSCR, IRR in 90 seconds', category: 'underwriting' },
  { slug: 'feasibility-analyst', name: 'Feasibility Analyst', type: 'form', icon: '🏗️', description: 'Zoning, entitlement, envelope math', category: 'underwriting' },
  { slug: 'deal-memo-writer', name: 'Deal Memo Writer', type: 'chat', icon: '📝', description: 'IC-ready memo in one click', category: 'underwriting' },
  { slug: 'asset-manager', name: 'Asset Manager', type: 'chat', icon: '🏢', description: 'Weekly portfolio scorecard + anomaly flags', category: 'portfolio' },
  { slug: 'strategy-ops', name: 'Strategy & Ops', type: 'chat', icon: '🎯', description: 'Weekly executive brief, priorities', category: 'portfolio' },
  { slug: 'lp-communications', name: 'LP Communications', type: 'chat', icon: '💼', description: 'Quarterly updates, distribution letters', category: 'portfolio' },
  { slug: 'acquisitions-coordinator', name: 'Acquisitions Coord.', type: 'chat', icon: '🤝', description: 'Diligence checklist, closing tracker', category: 'portfolio' },
  { slug: 'tax-1031-watchdog', name: 'Tax / 1031 Watchdog', type: 'form', icon: '🔢', description: '1031 deadlines, cost seg, depreciation', category: 'portfolio' },
]

export const AGENT_BY_SLUG = Object.fromEntries(AGENTS.map(a => [a.slug, a]))

export const AGENTS_BY_CATEGORY = {
  sourcing: AGENTS.filter(a => a.category === 'sourcing'),
  underwriting: AGENTS.filter(a => a.category === 'underwriting'),
  portfolio: AGENTS.filter(a => a.category === 'portfolio'),
}
