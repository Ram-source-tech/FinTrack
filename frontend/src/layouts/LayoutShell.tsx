import type { ReactNode } from 'react'
import Sidebar, { type Page } from '../components/Sidebar'
import Topbar from '../components/Topbar'
import type { User } from '../services/api'

export default function LayoutShell({page,user,onNavigate,onMenu,onClose,onTheme,dark,sidebarOpen,demoMode=false,children}:{
  page:Page;user:User;onNavigate:(page:Page)=>void;onMenu:()=>void;onClose:()=>void;
  onTheme:()=>void;dark:boolean;sidebarOpen:boolean;demoMode?:boolean;children:ReactNode
}) {
  return <div className="app-shell"><Sidebar page={page} onNavigate={onNavigate} open={sidebarOpen} onClose={onClose}/>
    <div className="main-area"><Topbar title={page} user={user} onMenu={onMenu} onTheme={onTheme} dark={dark}/>
      <main className="mx-auto max-w-[1500px] p-5 sm:p-7 xl:p-9">{demoMode&&<div role="status" className="mb-5 rounded-xl border border-amber-300/20 bg-amber-400/[.06] px-4 py-2.5 text-[10px] font-bold tracking-wider text-amber-200">FAKE SAMPLE DATA · SAVED IN THIS BROWSER ONLY</div>}<div className="animate-[fadeIn_.3s_ease]">{children}</div>
        <footer className="mt-10 flex flex-wrap justify-between gap-2 border-t border-slate-800/60 pt-5 text-[10px] text-slate-600"><span>© {new Date().getFullYear()} FinTrack. Personal finance, made clear.</span><span className="flex items-center gap-1"><span className="h-1.5 w-1.5 rounded-full bg-teal-300"/> MySQL 8 · FastAPI · React</span></footer>
      </main>
    </div>
  </div>
}
