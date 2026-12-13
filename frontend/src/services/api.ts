import { fakeApi } from './demoApi'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'
export const isDemoMode = import.meta.env.VITE_DEMO_MODE === 'true'
  || (typeof window !== 'undefined' && new URLSearchParams(window.location.search).get('demo') === 'true')

export function getToken() { return localStorage.getItem('fintrack_token') }
export function setToken(token: string | null) { token ? localStorage.setItem('fintrack_token', token) : localStorage.removeItem('fintrack_token') }

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  if (isDemoMode) return fakeApi<T>(path, options)

  const headers = new Headers(options.headers)
  if (!(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try { const body = await response.json(); message = body.detail || message } catch { /* response may be plain text */ }
    throw new Error(message)
  }
  if (response.headers.get('content-type')?.includes('text/csv')) {
    return (await response.blob()) as T
  }
  return response.status === 204 ? (undefined as T) : response.json()
}

export interface User { id: number; full_name: string; email: string; currency: string; timezone: string }
export interface Transaction { id: number; account_id: number; category_id: number; payment_method_id: number | null; transaction_type: 'income'|'expense'; amount: number; transaction_date: string; description: string; category_name: string; account_name: string; payment_method_name: string | null }
export interface Category { id: number; name: string; category_type: 'income'|'expense'; icon: string; color: string }
export interface Account { id: number; name: string; account_type: string; currency: string }
export interface PaymentMethod { id: number; name: string; method_type: string }
export interface Budget { id: number; category_id: number|null; category_name: string; period_start: string; period_end: string; amount: number; spent: number; remaining: number; utilization_pct: number; status: string; alert_threshold: number; notes?: string }
export interface Goal { id: number; name: string; target_amount: number; saved_amount: number; target_date: string|null; status: string; completion_pct: number; notes?: string }
export const money = (amount: number, currency = 'INR') => new Intl.NumberFormat('en-IN', { style: 'currency', currency, maximumFractionDigits: 0 }).format(amount || 0)
