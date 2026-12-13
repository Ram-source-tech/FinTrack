import { Bell, ChevronDown, Menu, Moon, Search, Sun } from 'lucide-react'
import type { User } from '../services/api'

export default function Topbar({title,user,onMenu,onTheme,dark}:{title:string;user:User;onMenu:()=>void;onTheme:()=>void;dark:boolean}) {
  return <header className="sticky top-0 z-10 flex h-[78px] items-center justify-between border-b border-slate-700/30 bg-[#0b1020]/85 px-5 backdrop-blur-xl sm:px-8">
    <div className="flex items-center gap-3"><button onClick={onMenu} className="rounded-lg p-2 text-slate-400 hover:bg-white/5 lg:hidden"><Menu size={19}/></button><div><div className="font-display text-lg font-bold text-white">{title}</div><div className="hidden text-[11px] text-slate-500 sm:block">A clearer view of your money, every day.</div></div></div>
    <div className="flex items-center gap-2 sm:gap-4">
      <div className="hidden w-52 items-center gap-2 rounded-xl border border-slate-700/50 bg-slate-900/60 px-3 py-2 md:flex"><Search size={15} className="text-slate-500"/><input aria-label="Search" placeholder="Search insights..." className="w-full bg-transparent text-xs text-slate-200 outline-none placeholder:text-slate-600" onKeyDown={e=>{if(e.key==='Enter') window.dispatchEvent(new CustomEvent('fintrack-search',{detail:(e.target as HTMLInputElement).value}))}}/><kbd className="rounded border border-slate-700 px-1 text-[9px] text-slate-600">↵</kbd></div>
      <button onClick={onTheme} aria-label="Toggle theme" className="rounded-xl border border-slate-700/50 p-2.5 text-slate-400 hover:text-teal-200">{dark?<Sun size={16}/>:<Moon size={16}/>}</button>
      <button aria-label="Notifications" className="relative rounded-xl border border-slate-700/50 p-2.5 text-slate-400"><Bell size={16}/><span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-teal-300"/></button>
      <div className="hidden h-8 w-px bg-slate-700/60 sm:block"/>
      <button className="flex items-center gap-2"><div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-indigo-400 to-violet-500 text-xs font-bold text-white">{user.full_name.split(' ').map(n=>n[0]).slice(0,2).join('').toUpperCase()}</div><div className="hidden text-left sm:block"><div className="text-xs font-semibold text-slate-200">{user.full_name}</div><div className="text-[10px] text-slate-500">Personal account</div></div><ChevronDown size={14} className="hidden text-slate-500 sm:block"/></button>
    </div>
  </header>
}
