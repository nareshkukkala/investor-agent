import { useState, useEffect } from 'react'
import { streamAnalyzeFetch, listFormResults } from '../api/analyze'
import type { AgentMeta } from '../constants/agents'
import type { FormResult } from '../types'

interface FieldDef {
  key: string
  label: string
  type: 'number' | 'text' | 'select'
  required: boolean
  options?: string[]
  placeholder?: string
}

const FORM_FIELDS: Record<string, FieldDef[]> = {
  'financial-analyst': [
    { key: 'purchase_price', label: 'Purchase Price ($)', type: 'number', required: true, placeholder: '2400000' },
    { key: 'gross_income', label: 'Gross Income T12 ($)', type: 'number', required: true, placeholder: '312000' },
    { key: 'operating_expenses', label: 'Operating Expenses ($)', type: 'number', required: true, placeholder: '98400' },
    { key: 'vacancy_rate', label: 'Vacancy Rate (%)', type: 'number', required: false, placeholder: '7' },
    { key: 'ltv', label: 'LTV (%)', type: 'number', required: true, placeholder: '70' },
    { key: 'interest_rate', label: 'Interest Rate (%)', type: 'number', required: true, placeholder: '7.25' },
    { key: 'amortization_years', label: 'Amortization (yrs)', type: 'number', required: false, placeholder: '30' },
    { key: 'hold_period_years', label: 'Hold Period (yrs)', type: 'number', required: false, placeholder: '5' },
  ],
  'feasibility-analyst': [
    { key: 'address', label: 'Full Property Address', type: 'text', required: true, placeholder: '742 Evergreen Terrace, Springfield IL 62704' },
    { key: 'parcel_id', label: 'Parcel ID / APN', type: 'text', required: false, placeholder: 'Optional' },
    { key: 'intended_use', label: 'Intended Use', type: 'select', required: true, options: ['As-is hold', 'Value-add', 'Change-of-use', 'Ground-up'] },
    { key: 'asset_class', label: 'Asset Class', type: 'select', required: true, options: ['SFR', 'Multi', 'Mixed-use', 'Retail', 'Industrial', 'Land'] },
    { key: 'proposed_unit_count', label: 'Proposed Units', type: 'number', required: false, placeholder: 'Optional' },
    { key: 'proposed_height', label: 'Proposed Height (ft)', type: 'number', required: false, placeholder: 'Optional' },
  ],
  'tax-1031-watchdog': [
    { key: 'properties_count', label: 'Number of Properties', type: 'number', required: true, placeholder: '3' },
    { key: 'active_1031_count', label: 'Active 1031 Exchanges', type: 'number', required: false, placeholder: '0' },
    { key: 'entity_structure', label: 'Entity Structure', type: 'text', required: true, placeholder: 'e.g. 2 LLCs, 1 S-corp' },
    { key: 'recent_sales', label: 'Recent Sales (last 180 days)', type: 'text', required: false, placeholder: 'Describe any recent sales' },
    { key: 'portfolio_notes', label: 'Portfolio Notes', type: 'text', required: false, placeholder: 'Any additional context for the watchdog' },
  ],
}

export default function FormAgent({ agent }: { agent: AgentMeta }) {
  const fields = FORM_FIELDS[agent.slug] ?? []
  const [values, setValues] = useState<Record<string, string>>({})
  const [streaming, setStreaming] = useState(false)
  const [output, setOutput] = useState('')
  const [history, setHistory] = useState<FormResult[]>([])
  const [activeResultId, setActiveResultId] = useState<string | undefined>()

  useEffect(() => {
    listFormResults(agent.slug).then(setHistory).catch(console.error)
  }, [agent.slug])

  const set = (key: string, val: string) => setValues(prev => ({ ...prev, [key]: val }))

  const runAnalysis = async () => {
    const inputData: Record<string, unknown> = {}
    for (const f of fields) {
      const val = values[f.key]
      if (f.required && (val === undefined || val === '')) {
        alert(`${f.label} is required`)
        return
      }
      if (val) inputData[f.key] = f.type === 'number' ? Number(val) : val
    }
    setStreaming(true)
    setOutput('')
    let full = ''
    try {
      for await (const chunk of streamAnalyzeFetch(agent.slug, inputData)) {
        if (chunk.result_id) setActiveResultId(chunk.result_id)
        if (chunk.text) {
          full += chunk.text
          setOutput(full)
        }
      }
      const updated = await listFormResults(agent.slug)
      setHistory(updated)
    } catch (err) {
      if (err instanceof Error) setOutput(`Error: ${err.message}`)
    } finally {
      setStreaming(false)
    }
  }

  const loadResult = (result: FormResult) => {
    setActiveResultId(result.id)
    const raw = result.output_data?.raw
    if (typeof raw === 'string') setOutput(raw)
    for (const f of fields) {
      const val = result.input_data[f.key]
      if (val !== undefined) set(f.key, String(val))
    }
  }

  return (
    <div className="flex h-full">
      {/* History sidebar */}
      <div className="w-56 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
        <div className="text-slate-600 text-xs font-bold uppercase tracking-widest px-4 mb-3">Past Analyses</div>
        {history.length === 0 && <div className="px-4 text-slate-600 text-xs">No past runs</div>}
        {history.map(r => (
          <button
            key={r.id}
            onClick={() => loadResult(r)}
            className={`w-full text-left px-4 py-2.5 text-xs ${r.id === activeResultId ? 'bg-slate-800 text-slate-200' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`}
          >
            {new Date(r.created_at).toLocaleDateString()}
          </button>
        ))}
      </div>

      {/* Form + output */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="mb-4">
          <div className="text-white font-semibold text-sm">{agent.icon} {agent.name}</div>
          <div className="text-slate-500 text-xs">{agent.description}</div>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          {fields.map(f => (
            <div key={f.key}>
              <label className="text-slate-500 text-xs font-semibold uppercase tracking-wide block mb-1.5">
                {f.label}{f.required && ' *'}
              </label>
              {f.type === 'select' ? (
                <select
                  value={values[f.key] ?? ''}
                  onChange={e => set(f.key, e.target.value)}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-blue-600"
                >
                  <option value="">Select...</option>
                  {(f.options ?? []).map(o => <option key={o} value={o}>{o}</option>)}
                </select>
              ) : (
                <input
                  type={f.type}
                  value={values[f.key] ?? ''}
                  onChange={e => set(f.key, e.target.value)}
                  placeholder={f.placeholder}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-600"
                />
              )}
            </div>
          ))}
        </div>

        <button
          onClick={() => void runAnalysis()}
          disabled={streaming}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-40 text-white text-sm font-semibold py-3 px-8 rounded-lg mb-6"
        >
          {streaming ? 'Analyzing…' : 'Run Analysis →'}
        </button>

        {(output || streaming) && (
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
            <div className="text-blue-400 text-xs font-bold mb-3">ANALYSIS OUTPUT</div>
            <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap font-mono">
              {output}
              {streaming && <span className="inline-block w-1.5 h-4 bg-blue-400 ml-0.5 animate-pulse align-middle" />}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
