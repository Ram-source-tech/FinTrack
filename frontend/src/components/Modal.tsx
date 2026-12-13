import type { ReactNode } from 'react'
import { X } from 'lucide-react'
export default function Modal({title,children,onClose}:{title:string;children:ReactNode;onClose:()=>void}) {
  return <div className="fixed inset-0 z-50 grid place-items-center bg-black/70 p-4 backdrop-blur-sm" onMouseDown={e=>{if(e.target===e.currentTarget)onClose()}}><div className="surface max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-3xl p-6 shadow-2xl"><div className="mb-5 flex items-center justify-between"><h2 className="font-display text-lg font-bold text-white">{title}</h2><button onClick={onClose} className="rounded-lg p-2 text-slate-500 hover:bg-white/5"><X size={18}/></button></div>{children}</div></div>
}
