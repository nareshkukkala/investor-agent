export default function StreamingMessage({ text }: { text: string }) {
  return (
    <div className="bg-slate-800 rounded-xl px-4 py-3 max-w-[85%]">
      <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>
      <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap">
        {text}
        <span className="inline-block w-1.5 h-4 bg-blue-400 ml-0.5 animate-pulse align-middle" />
      </div>
    </div>
  )
}
