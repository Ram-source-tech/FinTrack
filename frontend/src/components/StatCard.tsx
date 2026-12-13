import type { ReactNode } from 'react'

export default function StatCard({label,value,change,icon,tone,footnote}:{label:string;value:string;change?:string;icon:ReactNode;tone:'teal'|'blue'|'violet'|'amber';footnote:string}) {
  const tones={teal:'bg-teal-300/10 text-teal-200',blue:'bg-blue-400/10 text-blue-300',violet:'bg-violet-400/10 text-violet-300',amber:'bg-amber-300/10 text-amber-200'}
  return <div className="surface rounded-2xl p-5 transition duration-300 hover:-translate-y-0.5 hover:border-slate-500/30">
    <div className="flex items-start justify-between"><div className="text-[12px] font-medium text-slate-400">{label}</div><div className={`grid h-9 w-9 place-items-center rounded-xl ${tones[tone]}`}>{icon}</div></div>
    <div className="mt-4 font-display text-[25px] font-extrabold tracking-tight text-white">{value}</div>
    <div className="mt-2 flex items-center gap-2"><span className="text-[10px] font-semibold text-teal-300">{change||'Live from MySQL'}</span><span className="text-[10px] text-slate-600">{footnote}</span></div>
  </div>
}
