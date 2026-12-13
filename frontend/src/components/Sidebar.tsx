import { BarChart3, CreditCard, LayoutDashboard, PieChart, Repeat2, Settings, Tags, Target, Wallet, X } from 'lucide-react'

export type Page = 'Dashboard'|'Transactions'|'Categories'|'Budgets'|'Reports'|'Recurring Payments'|'Savings Goals'|'Settings'
const nav: {label: Page; icon: typeof LayoutDashboard; group: string}[] = [
  {label:'Dashboard',icon:LayoutDashboard,group:'OVERVIEW'},
  {label:'Transactions',icon:CreditCard,group:'MONEY'},
  {label:'Categories',icon:Tags,group:'MONEY'},
  {label:'Budgets',icon:Wallet,group:'MONEY'},
  {label:'Reports',icon:BarChart3,group:'INSIGHTS'},
  {label:'Recurring Payments',icon:Repeat2,group:'INSIGHTS'},
  {label:'Savings Goals',icon:Target,group:'PLANNING'},
  {label:'Settings',icon:Settings,group:'PLANNING'},
]

export default function Sidebar({page,onNavigate,open,onClose}:{page:Page;onNavigate:(p:Page)=>void;open:boolean;onClose:()=>void}) {
  const groups = [...new Set(nav.map(n=>n.group))]
  return <>
    {open && <button aria-label="Close navigation" onClick={onClose} className="fixed inset-0 z-20 bg-black/60 lg:hidden" />}
    <aside className={`sidebar ${open?'open':''}`}>
      <div className="flex items-center justify-between px-6 pt-7 pb-8">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-2xl bg-gradient-to-br from-teal-200 to-emerald-400 text-slate-950 shadow-glow"><PieChart size={21}/></div>
          <div><div className="font-display text-[19px] font-extrabold tracking-tight text-white">fintrack<span className="text-teal-300">.</span></div><div className="text-[10px] font-semibold tracking-[.18em] text-slate-500">PERSONAL FINANCE</div></div>
        </div>
        <button onClick={onClose} className="text-slate-500 lg:hidden"><X size={19}/></button>
      </div>
      <div className="px-4">
        {groups.map(group=><div key={group} className="mb-6">
          <div className="mb-2 px-3 text-[10px] font-bold tracking-[.17em] text-slate-600">{group}</div>
          <div className="space-y-1">{nav.filter(n=>n.group===group).map(item=>{
            const Icon=item.icon
            return <button key={item.label} onClick={()=>{onNavigate(item.label);onClose()}} className={`nav-item ${page===item.label?'active':''}`}><Icon size={17}/><span>{item.label}</span>{item.label==='Transactions'&&<span className="ml-auto rounded-md bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-400">DB</span>}</button>
          })}</div>
        </div>)}
      </div>
      <div className="mt-auto p-4">
        <div className="rounded-2xl border border-teal-300/10 bg-gradient-to-br from-teal-300/10 to-cyan-400/5 p-4">
          <div className="mb-2 flex items-center gap-2 text-teal-200"><BarChart3 size={16}/><span className="text-xs font-bold">Financial clarity</span></div>
          <p className="text-[11px] leading-5 text-slate-400">Small, consistent insights help turn everyday spending into better decisions.</p>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-800"><div className="h-full w-[72%] rounded-full bg-teal-300"/></div>
          <div className="mt-2 flex justify-between text-[10px] text-slate-500"><span>Built around your data</span><span>FinTrack</span></div>
        </div>
        <div className="mt-4 flex items-center gap-2 px-2 text-[10px] text-slate-600"><span className="h-1.5 w-1.5 rounded-full bg-emerald-400"/> MySQL-powered analytics</div>
      </div>
    </aside>
  </>
}
