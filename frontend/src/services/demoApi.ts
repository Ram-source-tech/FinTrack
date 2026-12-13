import type { Budget, Category, Goal, Transaction, User } from './api'

interface DemoBudget {
  id: number
  category_id: number | null
  period_start: string
  period_end: string
  amount: number
  alert_threshold: number
  notes: string
}

interface DemoRecurring {
  id: number
  account_id: number
  category_id: number
  payment_method_id: number | null
  transaction_type: 'income' | 'expense'
  amount: number
  description: string
  frequency: string
  start_date: string
  next_due_date: string
  end_date: string | null
  is_active: boolean
}

interface DemoStore {
  transactions: Transaction[]
  budgets: DemoBudget[]
  goals: Goal[]
  recurring: DemoRecurring[]
  categories: Category[]
  nextId: number
}

interface TransactionInput {
  account_id: number
  category_id: number
  payment_method_id: number | null
  transaction_type: 'income' | 'expense'
  amount: number
  transaction_date: string
  description: string
}

const STORAGE_KEY = 'fintrack_fake_demo_v1'
const DEMO_USER: User = {
  id: 1,
  full_name: 'FinTrack Demo User',
  email: 'demo@fintrack.local',
  currency: 'INR',
  timezone: 'Asia/Kolkata',
}

const ACCOUNTS = [
  { id: 1, name: 'Primary Bank', account_type: 'bank', currency: 'INR' },
  { id: 2, name: 'Savings Account', account_type: 'savings', currency: 'INR' },
]

const PAYMENT_METHODS = [
  { id: 1, name: 'Cash', method_type: 'cash' },
  { id: 2, name: 'UPI', method_type: 'upi' },
  { id: 3, name: 'Debit Card', method_type: 'debit_card' },
  { id: 4, name: 'Net Banking', method_type: 'net_banking' },
]

const CATEGORY_SEED: Category[] = [
  { id: 1, name: 'Food', category_type: 'expense', icon: 'utensils', color: '#F59E0B' },
  { id: 2, name: 'Transport', category_type: 'expense', icon: 'car-front', color: '#3B82F6' },
  { id: 3, name: 'Shopping', category_type: 'expense', icon: 'shopping-bag', color: '#A855F7' },
  { id: 4, name: 'Education', category_type: 'expense', icon: 'graduation-cap', color: '#14B8A6' },
  { id: 5, name: 'Healthcare', category_type: 'expense', icon: 'heart-pulse', color: '#EF4444' },
  { id: 6, name: 'Entertainment', category_type: 'expense', icon: 'clapperboard', color: '#EC4899' },
  { id: 7, name: 'Rent', category_type: 'expense', icon: 'house', color: '#64748B' },
  { id: 8, name: 'Bills', category_type: 'expense', icon: 'receipt-text', color: '#F97316' },
  { id: 9, name: 'Other Expense', category_type: 'expense', icon: 'circle-ellipsis', color: '#94A3B8' },
  { id: 10, name: 'Salary', category_type: 'income', icon: 'briefcase-business', color: '#10B981' },
  { id: 11, name: 'Freelance', category_type: 'income', icon: 'laptop', color: '#06B6D4' },
  { id: 12, name: 'Other Income', category_type: 'income', icon: 'wallet', color: '#84CC16' },
]

function pad(value: number): string {
  return String(value).padStart(2, '0')
}

function dateString(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

function firstOfMonth(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-01`
}

function monthEnd(date: Date): string {
  return dateString(new Date(date.getFullYear(), date.getMonth() + 1, 0))
}

function dateAt(day: number, monthOffset: number, today: Date): string {
  const date = new Date(today.getFullYear(), today.getMonth() - monthOffset, 1)
  const lastDay = new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate()
  const cap = monthOffset === 0 ? today.getDate() : lastDay
  date.setDate(Math.min(day, cap))
  return dateString(date)
}

function makeTransaction(
  id: number,
  categoryId: number,
  type: 'income' | 'expense',
  amount: number,
  transactionDate: string,
  description: string,
  paymentMethodId: number | null,
): Transaction {
  const category = CATEGORY_SEED.find((item) => item.id === categoryId)
  return {
    id,
    account_id: 1,
    category_id: categoryId,
    payment_method_id: paymentMethodId,
    transaction_type: type,
    amount,
    transaction_date: transactionDate,
    description,
    category_name: category?.name ?? 'Other Expense',
    account_name: 'Primary Bank',
    payment_method_name: PAYMENT_METHODS.find((item) => item.id === paymentMethodId)?.name ?? null,
  }
}

function createSeed(): DemoStore {
  const today = new Date()
  const transactions: Transaction[] = []
  let nextId = 1

  for (let offset = 11; offset >= 0; offset -= 1) {
    transactions.push(makeTransaction(
      nextId++, 10, 'income', 68000 - offset * 250,
      dateAt(1, offset, today), 'Monthly salary', 4,
    ))
    transactions.push(makeTransaction(
      nextId++, 1, 'expense', 8200 + (offset % 4) * 350,
      dateAt(3, offset, today), 'Groceries and dining', 2,
    ))
    transactions.push(makeTransaction(
      nextId++, 7, 'expense', 15000,
      dateAt(5, offset, today), 'Monthly house rent', 4,
    ))
    transactions.push(makeTransaction(
      nextId++, 2, 'expense', 2600 + (offset % 3) * 200,
      dateAt(8, offset, today), 'Commute and fuel', 2,
    ))
    transactions.push(makeTransaction(
      nextId++, offset % 2 === 0 ? 8 : 6, 'expense', offset % 2 === 0 ? 2100 : 1400,
      dateAt(11, offset, today), offset % 2 === 0 ? 'Utilities and internet' : 'Family movie night', 3,
    ))
  }

  const currentMonth = firstOfMonth(today)
  const currentMonthEnd = monthEnd(today)
  const categories: Category[] = [...CATEGORY_SEED]
  const budgets: DemoBudget[] = [
    { id: 1, category_id: null, period_start: currentMonth, period_end: currentMonthEnd, amount: 42000, alert_threshold: 80, notes: 'Overall monthly spending limit' },
    { id: 2, category_id: 1, period_start: currentMonth, period_end: currentMonthEnd, amount: 11000, alert_threshold: 80, notes: 'Food budget' },
    { id: 3, category_id: 7, period_start: currentMonth, period_end: currentMonthEnd, amount: 16000, alert_threshold: 85, notes: 'Housing costs' },
  ]
  const goals: Goal[] = [
    { id: 4, name: 'Emergency Fund', target_amount: 150000, saved_amount: 62000, target_date: dateString(new Date(today.getFullYear() + 1, today.getMonth(), today.getDate())), status: 'active', completion_pct: 41.33, notes: 'Build a six-month safety buffer' },
    { id: 5, name: 'New Laptop', target_amount: 90000, saved_amount: 42000, target_date: dateString(new Date(today.getFullYear(), today.getMonth() + 8, today.getDate())), status: 'active', completion_pct: 46.67, notes: 'Savings for a work laptop' },
    { id: 6, name: 'Travel Fund', target_amount: 80000, saved_amount: 80000, target_date: null, status: 'completed', completion_pct: 100, notes: 'A sample completed goal' },
  ]
  const recurring: DemoRecurring[] = [
    { id: 7, account_id: 1, category_id: 7, payment_method_id: 4, transaction_type: 'expense', amount: 15000, description: 'House rent', frequency: 'monthly', start_date: dateAt(1, 5, today), next_due_date: dateAt(1, -1, today), end_date: null, is_active: true },
    { id: 8, account_id: 1, category_id: 8, payment_method_id: 3, transaction_type: 'expense', amount: 2100, description: 'Internet and utilities', frequency: 'monthly', start_date: dateAt(1, 3, today), next_due_date: dateAt(21, 0, today), end_date: null, is_active: true },
    { id: 9, account_id: 2, category_id: 11, payment_method_id: 4, transaction_type: 'income', amount: 5000, description: 'Freelance retainer', frequency: 'monthly', start_date: dateAt(1, 2, today), next_due_date: dateAt(1, -1, today), end_date: null, is_active: true },
  ]

  return { transactions, budgets, goals, recurring, categories, nextId: Math.max(nextId, 10) }
}

function isDemoStore(value: unknown): value is DemoStore {
  if (!value || typeof value !== 'object') return false
  const store = value as Partial<DemoStore>
  return Array.isArray(store.transactions)
    && Array.isArray(store.budgets)
    && Array.isArray(store.goals)
    && Array.isArray(store.recurring)
    && Array.isArray(store.categories)
    && typeof store.nextId === 'number'
}

function loadStore(): DemoStore {
  const stored = localStorage.getItem(STORAGE_KEY)
  if (stored === null) {
    const seed = createSeed()
    localStorage.setItem(STORAGE_KEY, JSON.stringify(seed))
    return seed
  }

  let parsed: unknown
  try {
    parsed = JSON.parse(stored)
  } catch {
    throw new Error('Saved demo data is unreadable. Clear this browser’s FinTrack demo storage and reload.')
  }
  if (!isDemoStore(parsed)) {
    throw new Error('Saved demo data has an invalid format. Clear this browser’s FinTrack demo storage and reload.')
  }
  return parsed
}

function saveStore(store: DemoStore): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(store))
}

function categoryName(store: DemoStore, categoryId: number | null): string {
  if (categoryId === null) return 'Overall budget'
  return store.categories.find((category) => category.id === categoryId)?.name ?? 'Custom category'
}

function spendingFor(
  store: DemoStore,
  categoryId: number | null,
  start: string,
  end: string,
): number {
  return store.transactions
    .filter((item) => item.transaction_type === 'expense'
      && item.transaction_date >= start
      && item.transaction_date <= end
      && (categoryId === null || item.category_id === categoryId))
    .reduce((total, item) => total + item.amount, 0)
}

function budgetRows(store: DemoStore): Budget[] {
  return store.budgets.map((budget) => {
    const spent = spendingFor(store, budget.category_id, budget.period_start, budget.period_end)
    const utilization = budget.amount ? Math.round((spent / budget.amount) * 10000) / 100 : 0
    return {
      ...budget,
      category_name: categoryName(store, budget.category_id),
      spent,
      utilization_pct: utilization,
      remaining: Math.max(budget.amount - spent, 0),
      status: utilization > 100 ? 'EXCEEDED' : utilization >= budget.alert_threshold ? 'WARNING' : 'ON_TRACK',
    }
  })
}

function transactionFromInput(store: DemoStore, input: TransactionInput, id: number): Transaction {
  const account = ACCOUNTS.find((item) => item.id === input.account_id)
  const category = store.categories.find((item) => item.id === input.category_id)
  const method = PAYMENT_METHODS.find((item) => item.id === input.payment_method_id)
  if (!account || !category || category.category_type !== input.transaction_type) {
    throw new Error('Choose a valid sample account and matching transaction category.')
  }
  return {
    ...input,
    id,
    category_name: category.name,
    account_name: account.name,
    payment_method_name: method?.name ?? null,
  }
}

function parseBody(options: RequestInit): Record<string, unknown> {
  if (typeof options.body !== 'string') return {}
  const parsed: unknown = JSON.parse(options.body)
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return {}
  return parsed as Record<string, unknown>
}

function transactionInput(body: Record<string, unknown>): TransactionInput {
  const transactionType = body.transaction_type
  const input: TransactionInput = {
    account_id: Number(body.account_id),
    category_id: Number(body.category_id),
    payment_method_id: body.payment_method_id === null || body.payment_method_id === undefined
      ? null
      : Number(body.payment_method_id),
    transaction_type: transactionType === 'income' ? 'income' : 'expense',
    amount: Number(body.amount),
    transaction_date: String(body.transaction_date ?? ''),
    description: String(body.description ?? ''),
  }
  if (transactionType !== 'income' && transactionType !== 'expense') {
    throw new Error('Choose a valid sample transaction type.')
  }
  if (!Number.isInteger(input.account_id) || !Number.isInteger(input.category_id)
    || !Number.isFinite(input.amount) || input.amount <= 0
    || !input.transaction_date || input.description.length < 2) {
    throw new Error('Enter valid sample transaction details.')
  }
  return input
}

function transactionQuery(store: DemoStore, params: URLSearchParams): {
  items: Transaction[]
  total: number
  total_pages: number
} {
  const search = (params.get('search') ?? '').toLowerCase()
  const kind = params.get('transaction_type')
  const filtered = store.transactions
    .filter((item) => (!kind || item.transaction_type === kind)
      && (!search || `${item.description} ${item.category_name} ${item.account_name}`.toLowerCase().includes(search)))
    .sort((a, b) => b.transaction_date.localeCompare(a.transaction_date) || b.id - a.id)
  const pageSize = Math.max(1, Number(params.get('page_size')) || 10)
  const page = Math.max(1, Number(params.get('page')) || 1)
  return {
    items: filtered.slice((page - 1) * pageSize, page * pageSize),
    total: filtered.length,
    total_pages: Math.max(1, Math.ceil(filtered.length / pageSize)),
  }
}

function monthlyReport(store: DemoStore, year: number, month: number) {
  const period = `${year}-${pad(month)}`
  const items = store.transactions.filter((item) => item.transaction_date.startsWith(period))
  const income = items.filter((item) => item.transaction_type === 'income').reduce((sum, item) => sum + item.amount, 0)
  const expenses = items.filter((item) => item.transaction_type === 'expense')
  const totals = new Map<string, number>()
  for (const item of expenses) totals.set(item.category_name, (totals.get(item.category_name) ?? 0) + item.amount)
  return {
    year,
    month,
    income,
    expenses: expenses.reduce((sum, item) => sum + item.amount, 0),
    net_savings: income - expenses.reduce((sum, item) => sum + item.amount, 0),
    transaction_count: items.length,
    categories: [...totals].map(([category, amount]) => ({ category, amount })).sort((a, b) => b.amount - a.amount),
  }
}

function periodReport(store: DemoStore, params: URLSearchParams) {
  const granularity = params.get('granularity') ?? 'monthly'
  const start = params.get('start_date') ?? `${new Date().getFullYear()}-01-01`
  const end = params.get('end_date') ?? dateString(new Date())
  const grouped = new Map<string, Transaction[]>()

  for (const item of store.transactions) {
    if (item.transaction_date < start || item.transaction_date > end) continue
    const date = new Date(`${item.transaction_date}T12:00:00`)
    let key = item.transaction_date
    if (granularity === 'monthly') key = item.transaction_date.slice(0, 7)
    if (granularity === 'yearly') key = item.transaction_date.slice(0, 4)
    if (granularity === 'weekly') {
      const monday = new Date(date)
      monday.setDate(date.getDate() - ((date.getDay() + 6) % 7))
      key = dateString(monday)
    }
    grouped.set(key, [...(grouped.get(key) ?? []), item])
  }

  return [...grouped].sort(([a], [b]) => a.localeCompare(b)).map(([period, items]) => {
    const income = items.filter((item) => item.transaction_type === 'income').reduce((sum, item) => sum + item.amount, 0)
    const expenses = items.filter((item) => item.transaction_type === 'expense').reduce((sum, item) => sum + item.amount, 0)
    return { period, income, expenses, net_savings: income - expenses, transaction_count: items.length }
  })
}

function csvEscape(value: unknown): string {
  const text = value === null || value === undefined ? '' : String(value)
  return `"${text.replace(/"/g, '""')}"`
}

export async function fakeApi<T>(path: string, options: RequestInit = {}): Promise<T> {
  const url = new URL(path, window.location.origin)
  const route = url.pathname.replace(/^\/api/, '')
  const method = (options.method ?? 'GET').toUpperCase()
  const body = parseBody(options)
  const store = loadStore()
  let changed = false
  let result: unknown

  if (route === '/auth/me' && method === 'GET') {
    result = DEMO_USER
  } else if (route === '/accounts' && method === 'GET') {
    result = ACCOUNTS
  } else if (route === '/payment-methods' && method === 'GET') {
    result = PAYMENT_METHODS
  } else if (route === '/categories' && method === 'GET') {
    const categoryType = url.searchParams.get('category_type')
    result = store.categories.filter((item) => !categoryType || item.category_type === categoryType)
  } else if (route === '/categories' && method === 'POST') {
    const category: Category = {
      id: store.nextId++,
      name: String(body.name ?? 'Sample category'),
      category_type: body.category_type === 'income' ? 'income' : 'expense',
      icon: String(body.icon ?? 'circle-dollar-sign'),
      color: String(body.color ?? '#64748b'),
    }
    store.categories.push(category)
    changed = true
    result = { id: category.id, name: category.name, category_type: category.category_type, message: 'Sample category created' }
  } else if (route === '/transactions' && method === 'GET') {
    result = transactionQuery(store, url.searchParams)
  } else if (route === '/transactions' && method === 'POST') {
    const transaction = transactionFromInput(store, transactionInput(body), store.nextId++)
    store.transactions.push(transaction)
    changed = true
    result = transaction
  } else if (/^\/transactions\/\d+$/.test(route) && method === 'PUT') {
    const id = Number(route.split('/').pop())
    const index = store.transactions.findIndex((item) => item.id === id)
    if (index < 0) throw new Error('Sample transaction not found.')
    store.transactions[index] = transactionFromInput(store, transactionInput(body), id)
    changed = true
    result = store.transactions[index]
  } else if (/^\/transactions\/\d+$/.test(route) && method === 'DELETE') {
    const id = Number(route.split('/').pop())
    const originalLength = store.transactions.length
    store.transactions = store.transactions.filter((item) => item.id !== id)
    if (store.transactions.length === originalLength) throw new Error('Sample transaction not found.')
    changed = true
    result = { message: 'Sample transaction deleted' }
  } else if (route === '/dashboard/summary' && method === 'GET') {
    const today = dateString(new Date())
    const monthStart = firstOfMonth(new Date())
    const current = store.transactions.filter((item) => item.transaction_date >= monthStart && item.transaction_date <= today)
    const income = current.filter((item) => item.transaction_type === 'income').reduce((sum, item) => sum + item.amount, 0)
    const expenses = current.filter((item) => item.transaction_type === 'expense').reduce((sum, item) => sum + item.amount, 0)
    const netFlow = store.transactions.reduce((sum, item) => sum + (item.transaction_type === 'income' ? item.amount : -item.amount), 0)
    const overallBudget = store.budgets.find((item) => item.category_id === null
      && item.period_start <= today && item.period_end >= today)
    const budgetSpent = spendingFor(store, null, monthStart, today)
    result = {
      total_income: income,
      total_expenses: expenses,
      current_balance: 25000 + netFlow,
      monthly_savings: income - expenses,
      budget_utilization: overallBudget ? Math.round((budgetSpent / overallBudget.amount) * 10000) / 100 : 0,
      budget_amount: overallBudget?.amount ?? 0,
      budget_spent: budgetSpent,
      currency: DEMO_USER.currency,
    }
  } else if (route === '/dashboard/monthly-trends' && method === 'GET') {
    const months = Math.min(24, Math.max(3, Number(url.searchParams.get('months')) || 6))
    const today = new Date()
    result = Array.from({ length: months }, (_, index) => {
      const date = new Date(today.getFullYear(), today.getMonth() - months + index + 1, 1)
      const key = `${date.getFullYear()}-${pad(date.getMonth() + 1)}`
      const totals = store.transactions.filter((item) => item.transaction_date.startsWith(key))
      const income = totals.filter((item) => item.transaction_type === 'income').reduce((sum, item) => sum + item.amount, 0)
      const expenses = totals.filter((item) => item.transaction_type === 'expense').reduce((sum, item) => sum + item.amount, 0)
      return { month: date.toLocaleString('en', { month: 'short', year: 'numeric' }), income, expenses, savings: income - expenses }
    })
  } else if (route === '/dashboard/category-breakdown' && method === 'GET') {
    const today = dateString(new Date())
    const byCategory = new Map<string, { category: string; color: string; amount: number }>()
    for (const item of store.transactions) {
      if (item.transaction_type !== 'expense' || !item.transaction_date.startsWith(today.slice(0, 7)) || item.transaction_date > today) continue
      const color = store.categories.find((category) => category.id === item.category_id)?.color ?? '#64748b'
      const current = byCategory.get(item.category_name) ?? { category: item.category_name, color, amount: 0 }
      current.amount += item.amount
      byCategory.set(item.category_name, current)
    }
    result = [...byCategory.values()].sort((a, b) => b.amount - a.amount)
  } else if (route === '/budgets' && method === 'GET') {
    result = budgetRows(store)
  } else if (route === '/budgets' && method === 'POST') {
    const budget: DemoBudget = {
      id: store.nextId++,
      category_id: body.category_id === null || body.category_id === undefined ? null : Number(body.category_id),
      period_start: String(body.period_start),
      period_end: String(body.period_end),
      amount: Number(body.amount),
      alert_threshold: Number(body.alert_threshold ?? 80),
      notes: String(body.notes ?? ''),
    }
    store.budgets.push(budget)
    changed = true
    result = { id: budget.id, message: 'Sample budget created' }
  } else if (/^\/budgets\/\d+$/.test(route) && method === 'DELETE') {
    const id = Number(route.split('/').pop())
    const originalLength = store.budgets.length
    store.budgets = store.budgets.filter((item) => item.id !== id)
    if (store.budgets.length === originalLength) throw new Error('Sample budget not found.')
    changed = true
    result = { message: 'Sample budget deleted' }
  } else if (route === '/goals' && method === 'GET') {
    result = store.goals
  } else if (route === '/goals' && method === 'POST') {
    const goal: Goal = {
      id: store.nextId++,
      name: String(body.name ?? 'Sample goal'),
      target_amount: Number(body.target_amount),
      saved_amount: Number(body.saved_amount ?? 0),
      target_date: body.target_date ? String(body.target_date) : null,
      status: String(body.status ?? 'active'),
      completion_pct: 0,
      notes: String(body.notes ?? ''),
    }
    goal.completion_pct = goal.target_amount ? Math.min(100, Math.round((goal.saved_amount / goal.target_amount) * 10000) / 100) : 0
    store.goals.push(goal)
    changed = true
    result = { id: goal.id, message: 'Sample goal created' }
  } else if (/^\/goals\/\d+$/.test(route) && method === 'PUT') {
    const id = Number(route.split('/').pop())
    const index = store.goals.findIndex((item) => item.id === id)
    if (index < 0) throw new Error('Sample goal not found.')
    const target = Number(body.target_amount)
    const saved = Number(body.saved_amount)
    store.goals[index] = {
      ...store.goals[index],
      name: String(body.name ?? store.goals[index].name),
      target_amount: target,
      saved_amount: saved,
      target_date: body.target_date ? String(body.target_date) : null,
      status: String(body.status ?? store.goals[index].status),
      notes: String(body.notes ?? ''),
      completion_pct: target ? Math.min(100, Math.round((saved / target) * 10000) / 100) : 0,
    }
    changed = true
    result = { id, message: 'Sample goal updated' }
  } else if (route === '/recurring-transactions' && method === 'GET') {
    result = store.recurring.map((item) => ({
      id: item.id,
      description: item.description,
      amount: item.amount,
      transaction_type: item.transaction_type,
      frequency: item.frequency,
      next_due_date: item.next_due_date,
      is_active: item.is_active,
      category: categoryName(store, item.category_id),
      account: ACCOUNTS.find((account) => account.id === item.account_id)?.name ?? 'Account',
    }))
  } else if (route === '/recurring-transactions' && method === 'POST') {
    const item: DemoRecurring = {
      id: store.nextId++,
      account_id: Number(body.account_id),
      category_id: Number(body.category_id),
      payment_method_id: body.payment_method_id ? Number(body.payment_method_id) : null,
      transaction_type: body.transaction_type === 'income' ? 'income' : 'expense',
      amount: Number(body.amount),
      description: String(body.description ?? 'Sample recurring item'),
      frequency: String(body.frequency ?? 'monthly'),
      start_date: String(body.start_date),
      next_due_date: String(body.next_due_date),
      end_date: body.end_date ? String(body.end_date) : null,
      is_active: true,
    }
    store.recurring.push(item)
    changed = true
    result = { id: item.id, message: 'Sample recurring schedule created' }
  } else if (route === '/reports/monthly' && method === 'GET') {
    result = monthlyReport(store, Number(url.searchParams.get('year')) || new Date().getFullYear(),
      Number(url.searchParams.get('month')) || new Date().getMonth() + 1)
  } else if (route === '/reports/period' && method === 'GET') {
    result = periodReport(store, url.searchParams)
  } else if (route === '/reports/custom' && method === 'GET') {
    const start = url.searchParams.get('start_date') ?? ''
    const end = url.searchParams.get('end_date') ?? dateString(new Date())
    const items = store.transactions.filter((item) => item.transaction_date >= start && item.transaction_date <= end)
      .sort((a, b) => a.transaction_date.localeCompare(b.transaction_date) || a.id - b.id)
    if (url.searchParams.get('export') === 'csv') {
      const columns: (keyof Transaction)[] = [
        'id', 'transaction_date', 'description', 'transaction_type', 'category_name', 'amount',
        'account_name', 'payment_method_name',
      ]
      const rows = [columns.map(csvEscape).join(','), ...items.map((item) => columns.map((key) => csvEscape(item[key])).join(','))]
      result = new Blob([rows.join('\r\n')], { type: 'text/csv' })
    } else {
      result = { start_date: start, end_date: end, total: items.length, items }
    }
  } else {
    throw new Error(`Demo mode does not support ${method} ${route}.`)
  }

  if (changed) saveStore(store)
  return result as T
}
