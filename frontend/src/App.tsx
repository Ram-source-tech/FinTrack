import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { ArrowRight, Eye, EyeOff, LockKeyhole, Mail, PieChart, ShieldCheck, Sparkles, UserRound } from 'lucide-react'
import type { Page } from './components/Sidebar'
import LayoutShell from './layouts/LayoutShell'
import Dashboard from './pages/Dashboard'
import Transactions from './pages/Transactions'
import Budgets from './pages/Budgets'
import Goals from './pages/Goals'
import Reports from './pages/Reports'
import Recurring from './pages/Recurring'
import Categories from './pages/Categories'
import Settings from './pages/Settings'
import { api, getToken, setToken, type User } from './services/api'

type Toast={id:number;message:string;type:'success'|'error'}

export default function App() {
 const [user,setUser]=useState<User|null>(null);const [checking,setChecking]=useState(true);const [page,setPage]=useState<Page>('Dashboard');const [sidebarOpen,setSidebarOpen]=useState(false);const [dark,setDark]=useState(true);const [toast,setToast]=useState<Toast|null>(null)
 const notify=(message:string,type:'success'|'error'='success')=>{setToast({id:Date.now(),message,type});window.setTimeout(()=>setToast(null),3600)}
 useEffect(()=>{const token=getToken();if(!token){setChecking(false);return}api<User>('/auth/me').then(setUser).catch(()=>setToken(null)).finally(()=>setChecking(false))},[])
 useEffect(()=>{document.documentElement.classList.toggle('light',!dark)},[dark])
 useEffect(()=>{const handleSearch=()=>setPage('Transactions');window.addEventListener('fintrack-search',handleSearch);return()=>window.removeEventListener('fintrack-search',handleSearch)},[])
 const logout=()=>{setToken(null);setUser(null);setPage('Dashboard');notify('You have been signed out')}
 const onLogin=(next:User,token:string)=>{setToken(token);setUser(next);setPage('Dashboard');notify('Welcome to FinTrack')}
 if(checking)return <div className="grid min-h-screen place-items-center"><div className="text-center"><div className="mx-auto grid h-12 w-12 animate-pulse place-items-center rounded-2xl bg-teal-300/10 text-teal-200"><PieChart size={23}/></div><div className="mt-3 text-xs text-slate-500">Preparing your financial workspace...</div></div></div>
 if(!user)return <AuthScreen onLogin={onLogin} onToast={notify}/>
 const pages:Record<Page,ReactNode>={
  'Dashboard':<Dashboard user={user} onNavigate={setPage} onToast={notify}/>,
  'Transactions':<Transactions user={user} onToast={notify}/>,
  'Categories':<Categories onToast={notify}/>,
  'Budgets':<Budgets user={user} onToast={notify}/>,
  'Reports':<Reports user={user} onToast={notify}/>,
  'Recurring Payments':<Recurring user={user} onToast={notify}/>,
  'Savings Goals':<Goals user={user} onToast={notify}/>,
  'Settings':<Settings user={user} onLogout={logout}/>,
 }
 return <><LayoutShell page={page} user={user} onNavigate={setPage} onMenu={()=>setSidebarOpen(true)} onClose={()=>setSidebarOpen(false)} onTheme={()=>setDark(d=>!d)} dark={dark} sidebarOpen={sidebarOpen}>{pages[page]}</LayoutShell>{toast&&<div role="status" className={`fixed bottom-5 right-5 z-[80] flex max-w-[calc(100vw-40px)] items-center gap-3 rounded-xl border px-4 py-3 text-xs shadow-2xl ${toast.type==='success'?'border-teal-300/20 bg-[#102b2d] text-teal-100':'border-rose-300/20 bg-[#321a25] text-rose-100'}`}><span className={`h-2 w-2 rounded-full ${toast.type==='success'?'bg-teal-300':'bg-rose-300'}`}/>{toast.message}</div>}</>
}

function AuthScreen({onLogin,onToast}:{onLogin:(user:User,token:string)=>void;onToast:(m:string,t?:'success'|'error')=>void}) {
 const [mode,setMode]=useState<'login'|'register'>('login');const [email,setEmail]=useState('aarav@fintrack.demo');const [password,setPassword]=useState('Demo@12345');const [name,setName]=useState('');const [currency,setCurrency]=useState('INR');const [showPassword,setShowPassword]=useState(false);const [busy,setBusy]=useState(false);const [error,setError]=useState('')
 const submit=async(e:FormEvent)=>{e.preventDefault();setBusy(true);setError('');try{const result=await api<{access_token:string;user:User}>(mode==='login'?'/auth/login':'/auth/register',{method:'POST',body:JSON.stringify(mode==='login'?{email,password}:{full_name:name,email,password,currency})});onLogin(result.user,result.access_token)}catch(err){const m=(err as Error).message;setError(m);onToast(m,'error')}finally{setBusy(false)}}
 return <div className="relative grid min-h-screen overflow-hidden lg:grid-cols-[1.05fr_.95fr]"><div className="pointer-events-none absolute -left-40 top-[-150px] h-[500px] w-[500px] rounded-full bg-teal-300/[.07] blur-[110px]"/><div className="pointer-events-none absolute bottom-[-200px] right-[30%] h-[480px] w-[480px] rounded-full bg-indigo-500/[.08] blur-[110px]"/>
  <section className="relative hidden flex-col justify-between border-r border-slate-700/25 p-12 lg:flex xl:p-16"><div className="flex items-center gap-3"><div className="grid h-11 w-11 place-items-center rounded-2xl bg-gradient-to-br from-teal-200 to-emerald-400 text-slate-950"><PieChart size={22}/></div><div className="font-display text-xl font-extrabold text-white">fintrack<span className="text-teal-300">.</span></div></div><div className="max-w-xl"><div className="mb-5 inline-flex items-center gap-2 rounded-full border border-teal-300/15 bg-teal-300/[.06] px-3 py-1.5 text-[10px] font-bold tracking-[.15em] text-teal-200"><Sparkles size={12}/> CLARITY FOR EVERY DECISION</div><h1 className="font-display text-5xl font-extrabold leading-[1.12] tracking-tight text-white xl:text-6xl">Your money.<br/><span className="bg-gradient-to-r from-teal-200 to-cyan-300 bg-clip-text text-transparent">In better focus.</span></h1><p className="mt-6 max-w-md text-sm leading-7 text-slate-400">A calm, considered space to understand where your money comes from, where it goes, and what it can help you build.</p><div className="mt-12 grid max-w-lg grid-cols-2 gap-3"><Feature icon={<ShieldCheck size={17}/>} title="Private by design" text="User-scoped financial records"/><Feature icon={<PieChart size={17}/>} title="SQL-first analytics" text="Real reports powered by MySQL"/><Feature icon={<LockKeyhole size={17}/>} title="Secure access" text="Hashed passwords and JWT"/><Feature icon={<Sparkles size={17}/>} title="Clear insights" text="Budgets, trends and goals"/></div></div><div className="text-[10px] text-slate-600">FINTRACK · PERSONAL FINANCE & EXPENSE ANALYTICS</div></section>
  <section className="relative flex items-center justify-center px-5 py-12 sm:px-10"><div className="w-full max-w-[420px]"><div className="mb-8 flex items-center gap-3 lg:hidden"><div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-teal-200 to-emerald-400 text-slate-950"><PieChart size={20}/></div><div className="font-display text-lg font-extrabold text-white">fintrack<span className="text-teal-300">.</span></div></div><div className="surface rounded-[28px] p-7 sm:p-9"><div className="mb-7"><div className="text-[10px] font-bold tracking-[.18em] text-teal-200">{mode==='login'?'WELCOME BACK':'GET STARTED'}</div><h2 className="mt-2 font-display text-2xl font-extrabold text-white">{mode==='login'?'Sign in to FinTrack':'Create your account'}</h2><p className="mt-2 text-xs leading-5 text-slate-500">{mode==='login'?'Your financial overview is one step away.':'Start building a clearer picture of your finances.'}</p></div>
   <form onSubmit={submit} className="space-y-4">{mode==='register'&&<label className="block text-xs text-slate-400">Full name<div className="relative mt-2"><UserRound className="absolute left-3 top-3 text-slate-600" size={16}/><input required minLength={2} className="field pl-10" placeholder="Your name" value={name} onChange={e=>setName(e.target.value)}/></div></label>}<label className="block text-xs text-slate-400">Email address<div className="relative mt-2"><Mail className="absolute left-3 top-3 text-slate-600" size={16}/><input required type="email" className="field pl-10" placeholder="you@example.com" value={email} onChange={e=>setEmail(e.target.value)}/></div></label><label className="block text-xs text-slate-400">Password<div className="relative mt-2"><LockKeyhole className="absolute left-3 top-3 text-slate-600" size={16}/><input required minLength={8} type={showPassword?'text':'password'} className="field pl-10 pr-10" value={password} onChange={e=>setPassword(e.target.value)}/><button type="button" onClick={()=>setShowPassword(s=>!s)} className="absolute right-3 top-3 text-slate-600">{showPassword?<EyeOff size={16}/>:<Eye size={16}/>}</button></div></label>{mode==='register'&&<label className="block text-xs text-slate-400">Currency<select className="field mt-2" value={currency} onChange={e=>setCurrency(e.target.value)}><option>INR</option><option>USD</option><option>EUR</option><option>GBP</option></select></label>}
    {error&&<div className="rounded-xl border border-rose-300/15 bg-rose-400/[.06] px-3 py-2 text-[11px] text-rose-200">{error}</div>}<button disabled={busy} className="btn-primary mt-2 w-full py-3 text-xs disabled:opacity-50">{busy?'Please wait...':mode==='login'?'Sign in securely':'Create account'}<ArrowRight size={15}/></button></form>
   <div className="mt-6 text-center text-xs text-slate-500">{mode==='login'?"Don't have an account?":"Already have an account?"} <button onClick={()=>{setMode(mode==='login'?'register':'login');setError('')}} className="font-bold text-teal-200">{mode==='login'?'Create one':'Sign in'}</button></div>
   {mode==='login'&&<div className="mt-6 rounded-xl border border-slate-700/40 bg-slate-900/45 p-3"><div className="mb-1 text-[10px] font-bold uppercase tracking-wider text-slate-500">Demo access</div><div className="flex flex-wrap justify-between gap-2 text-[11px]"><span className="text-slate-400">aarav@fintrack.demo</span><button onClick={()=>{setEmail('aarav@fintrack.demo');setPassword('Demo@12345')}} className="font-semibold text-teal-200">Use demo credentials</button></div></div>}
   </div><div className="mt-5 flex items-center justify-center gap-2 text-[10px] text-slate-600"><ShieldCheck size={12}/> Protected with scrypt password hashing and JWT authentication</div></div></section>
 </div>
}
function Feature({icon,title,text}:{icon:ReactNode;title:string;text:string}){return <div className="rounded-2xl border border-slate-700/30 bg-slate-900/30 p-4"><div className="mb-3 text-teal-200">{icon}</div><div className="text-xs font-bold text-slate-200">{title}</div><div className="mt-1 text-[10px] text-slate-500">{text}</div></div>}
