from __future__ import annotations
import csv
from datetime import date
from decimal import Decimal
from io import StringIO
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import func, or_, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models.entities import (Account, Budget, Category, FinancialGoal, PaymentMethod,
                                 RecurringTransaction, Transaction, User)
from app.schemas.auth import LoginInput, RegisterInput, TokenOut, UserOut
from app.schemas.budget import BudgetInput, GoalInput
from app.schemas.transaction import TransactionInput
from app.schemas.catalog import CategoryInput
from app.schemas.recurring import RecurringInput
from app.services.ownership import validate_budget_category, validate_transaction_references

router = APIRouter()


def _require_authentication() -> None:
    if settings.auth_mode != "required":
        raise HTTPException(status_code=404, detail="Authentication is disabled in anonymous mode")


def _transaction_dict(row: Any) -> dict[str, Any]:
    return {
        "id": row.id, "account_id": row.account_id, "category_id": row.category_id,
        "payment_method_id": row.payment_method_id, "transaction_type": row.transaction_type,
        "amount": float(row.amount), "transaction_date": row.transaction_date,
        "description": row.description, "reference_code": row.reference_code,
        "category_name": row.category_name, "account_name": row.account_name,
        "payment_method_name": row.payment_method_name,
    }


def _get_transaction_query(user_id: int):
    return (select(Transaction.id, Transaction.account_id, Transaction.category_id,
                   Transaction.payment_method_id, Transaction.transaction_type, Transaction.amount,
                   Transaction.transaction_date, Transaction.description, Transaction.reference_code,
                   Category.name.label("category_name"), Account.name.label("account_name"),
                   PaymentMethod.name.label("payment_method_name"))
            .join(Category, Category.id == Transaction.category_id)
            .join(Account, Account.id == Transaction.account_id)
            .outerjoin(PaymentMethod, PaymentMethod.id == Transaction.payment_method_id)
            .where(Transaction.user_id == user_id))


@router.post("/auth/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterInput, db: Session = Depends(get_db)):
    _require_authentication()
    email = payload.email.lower()
    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(full_name=payload.full_name.strip(), email=email, password_hash=hash_password(payload.password),
                currency=payload.currency.upper())
    db.add(user)
    try:
        db.flush()
        db.add(Account(user_id=user.id, name="Main account", account_type="bank", opening_balance=Decimal("0.00"), currency=user.currency))
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Registration could not be completed")
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer", "user": user}


@router.post("/auth/login", response_model=TokenOut)
def login(payload: LoginInput, db: Session = Depends(get_db)):
    _require_authentication()
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer", "user": user}


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.get("/categories")
def list_categories(category_type: str | None = Query(default=None, pattern="^(income|expense)$"),
                    db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Category).where(or_(Category.user_id.is_(None), Category.user_id == user.id))
    if category_type:
        stmt = stmt.where(Category.category_type == category_type)
    return [{"id": c.id, "name": c.name, "category_type": c.category_type, "icon": c.icon, "color": c.color}
            for c in db.scalars(stmt.order_by(Category.category_type, Category.name)).all()]


@router.post("/categories", status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = Category(user_id=user.id, name=payload.name.strip(), category_type=payload.category_type,
                    icon=payload.icon, color=payload.color.upper(), is_system=False)
    db.add(item)
    try:
        db.commit(); db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A category with this name and type already exists")
    return {"id": item.id, "name": item.name, "category_type": item.category_type, "message": "Category created"}


@router.get("/payment-methods")
def list_payment_methods(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    methods = db.scalars(select(PaymentMethod).where(or_(PaymentMethod.user_id.is_(None), PaymentMethod.user_id == user.id)).order_by(PaymentMethod.name)).all()
    return [{"id": m.id, "name": m.name, "method_type": m.method_type} for m in methods]


@router.get("/accounts")
def list_accounts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    accounts = db.scalars(select(Account).where(Account.user_id == user.id, Account.is_active.is_(True)).order_by(Account.name)).all()
    return [{"id": a.id, "name": a.name, "account_type": a.account_type, "currency": a.currency} for a in accounts]


@router.get("/transactions")
def list_transactions(
    page: int = Query(default=1, ge=1), page_size: int = Query(default=10, ge=1, le=100),
    transaction_type: str | None = Query(default=None, pattern="^(income|expense)$"),
    category_id: int | None = Query(default=None, gt=0),
    start_date: date | None = None, end_date: date | None = None,
    search: str | None = Query(default=None, max_length=100),
    sort_by: str = Query(default="transaction_date", pattern="^(transaction_date|amount|description)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    if start_date and end_date and end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    stmt = _get_transaction_query(user.id)
    count_stmt = select(func.count(Transaction.id)).where(Transaction.user_id == user.id)
    conditions = []
    if transaction_type:
        conditions.append(Transaction.transaction_type == transaction_type)
    if category_id:
        conditions.append(Transaction.category_id == category_id)
    if start_date:
        conditions.append(Transaction.transaction_date >= start_date)
    if end_date:
        conditions.append(Transaction.transaction_date <= end_date)
    if search:
        conditions.append(Transaction.description.ilike(f"%{search}%"))
    if conditions:
        stmt = stmt.where(*conditions)
        count_stmt = count_stmt.where(*conditions)
    sort_col = {"transaction_date": Transaction.transaction_date, "amount": Transaction.amount,
                "description": Transaction.description}[sort_by]
    stmt = stmt.order_by(sort_col.desc() if sort_order == "desc" else sort_col.asc(), Transaction.id.desc())
    total = db.scalar(count_stmt) or 0
    rows = db.execute(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [_transaction_dict(r) for r in rows], "page": page, "page_size": page_size,
            "total": total, "total_pages": (total + page_size - 1) // page_size}


@router.post("/transactions", status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    validate_transaction_references(db, user.id, payload.account_id, payload.category_id,
                                    payload.transaction_type, payload.payment_method_id)
    item = Transaction(user_id=user.id, **payload.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Transaction conflicts with an existing reference code")
    return {"id": item.id, "message": "Transaction created"}


@router.put("/transactions/{transaction_id}")
def update_transaction(transaction_id: int, payload: TransactionInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found")
    validate_transaction_references(db, user.id, payload.account_id, payload.category_id,
                                    payload.transaction_type, payload.payment_method_id)
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Transaction update conflicts with an existing reference code")
    return {"id": item.id, "message": "Transaction updated"}


@router.delete("/transactions/{transaction_id}", status_code=status.HTTP_200_OK)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(item)
    db.commit()
    return {"message": "Transaction deleted"}


@router.get("/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = text("""
        SELECT
          COALESCE(SUM(CASE WHEN transaction_type='income' AND transaction_date >= DATE_FORMAT(CURDATE(),'%Y-%m-01') AND transaction_date <= CURDATE() THEN amount ELSE 0 END),0) AS month_income,
          COALESCE(SUM(CASE WHEN transaction_type='expense' AND transaction_date >= DATE_FORMAT(CURDATE(),'%Y-%m-01') AND transaction_date <= CURDATE() THEN amount ELSE 0 END),0) AS month_expenses,
          COALESCE(SUM(CASE WHEN transaction_type='income' THEN amount ELSE -amount END),0) AS net_flow
        FROM transactions WHERE user_id=:uid
    """)
    totals = db.execute(query, {"uid": user.id}).mappings().one()
    opening = db.scalar(select(func.coalesce(func.sum(Account.opening_balance), 0)).where(Account.user_id == user.id)) or 0
    current_balance = float(opening) + float(totals["net_flow"])
    month_income = float(totals["month_income"])
    month_expenses = float(totals["month_expenses"])
    month_savings = month_income - month_expenses
    budget_total = db.scalar(select(func.coalesce(func.sum(Budget.amount), 0)).where(
        Budget.user_id == user.id, Budget.period_start <= date.today(), Budget.period_end >= date.today(), Budget.category_id.is_(None))) or 0
    budget_spend = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.user_id == user.id, Transaction.transaction_type == "expense",
        Transaction.transaction_date >= date.today().replace(day=1), Transaction.transaction_date <= date.today())) or 0
    utilization = (float(budget_spend) / float(budget_total) * 100) if budget_total else 0
    return {"total_income": month_income, "total_expenses": month_expenses, "current_balance": current_balance,
            "monthly_savings": month_savings, "budget_utilization": round(utilization, 2),
            "budget_amount": float(budget_total), "budget_spent": float(budget_spend), "currency": user.currency}


@router.get("/dashboard/monthly-trends")
def monthly_trends(months: int = Query(default=6, ge=3, le=24), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(text("""
      WITH RECURSIVE calendar AS (
        SELECT DATE_FORMAT(DATE_SUB(CURDATE(), INTERVAL :back MONTH),'%Y-%m-01') AS month_start, 0 AS n
        UNION ALL SELECT DATE_ADD(month_start, INTERVAL 1 MONTH), n+1 FROM calendar WHERE n < :last_n
      ), totals AS (
        SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m-01')) AS month_start,
          SUM(CASE WHEN transaction_type='income' THEN amount ELSE 0 END) AS income,
          SUM(CASE WHEN transaction_type='expense' THEN amount ELSE 0 END) AS expenses
        FROM transactions WHERE user_id=:uid
          AND transaction_date >= DATE_FORMAT(DATE_SUB(CURDATE(), INTERVAL :back2 MONTH),'%Y-%m-01')
          AND transaction_date <= CURDATE()
        GROUP BY YEAR(transaction_date),MONTH(transaction_date)
      )
      SELECT DATE_FORMAT(c.month_start,'%b %Y') AS month,
        COALESCE(t.income,0) AS income,COALESCE(t.expenses,0) AS expenses,
        COALESCE(t.income,0)-COALESCE(t.expenses,0) AS savings
      FROM calendar c LEFT JOIN totals t ON t.month_start=c.month_start ORDER BY c.month_start
    """), {"back": months-1, "last_n": months-1, "back2": months-1, "uid": user.id}).mappings().all()
    return [dict(r) for r in rows]


@router.get("/dashboard/category-breakdown")
def category_breakdown(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(text("""
      SELECT c.id AS category_id,c.name AS category,c.color,SUM(t.amount) AS amount
      FROM transactions t JOIN categories c ON c.id=t.category_id
      WHERE t.user_id=:uid AND t.transaction_type='expense'
        AND t.transaction_date >= DATE_FORMAT(CURDATE(),'%Y-%m-01')
        AND t.transaction_date <= CURDATE()
      GROUP BY c.id,c.name,c.color ORDER BY amount DESC
    """), {"uid": user.id}).mappings().all()
    return [{**dict(r), "amount": float(r["amount"])} for r in rows]


@router.get("/budgets")
def list_budgets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(text("""
      SELECT b.id,b.category_id,COALESCE(c.name,'Overall budget') AS category_name,
        b.period_start,b.period_end,b.amount,b.alert_threshold,b.notes,
        COALESCE(SUM(t.amount),0) AS spent
      FROM budgets b LEFT JOIN categories c ON c.id=b.category_id
      LEFT JOIN transactions t ON t.user_id=b.user_id AND t.transaction_type='expense'
        AND t.transaction_date BETWEEN b.period_start AND b.period_end
        AND (b.category_id IS NULL OR t.category_id=b.category_id)
      WHERE b.user_id=:uid GROUP BY b.id,c.name ORDER BY b.period_start DESC,b.id DESC
    """), {"uid": user.id}).mappings().all()
    out = []
    for row in rows:
        spent = float(row["spent"])
        amount = float(row["amount"])
        pct = round(spent / amount * 100, 2) if amount else 0
        out.append({**dict(row), "amount": amount, "spent": spent, "utilization_pct": pct,
                    "remaining": max(amount-spent, 0),
                    "status": "EXCEEDED" if pct > 100 else "WARNING" if pct >= float(row["alert_threshold"]) else "ON_TRACK"})
    return out


@router.post("/budgets", status_code=status.HTTP_201_CREATED)
def create_budget(payload: BudgetInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.period_end < payload.period_start:
        raise HTTPException(status_code=422, detail="Budget end date must not be before start date")
    validate_budget_category(db, user.id, payload.category_id)
    item = Budget(user_id=user.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "message": "Budget created"}


@router.put("/budgets/{budget_id}")
def update_budget(budget_id: int, payload: BudgetInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user.id))
    if not item:
        raise HTTPException(status_code=404, detail="Budget not found")
    if payload.period_end < payload.period_start:
        raise HTTPException(status_code=422, detail="Budget end date must not be before start date")
    validate_budget_category(db, user.id, payload.category_id)
    for key, value in payload.model_dump().items(): setattr(item,key,value)
    db.commit()
    return {"id": item.id, "message": "Budget updated"}


@router.delete("/budgets/{budget_id}")
def delete_budget(budget_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Budget).where(Budget.id == budget_id, Budget.user_id == user.id))
    if not item: raise HTTPException(status_code=404, detail="Budget not found")
    db.delete(item); db.commit()
    return {"message": "Budget deleted"}


@router.get("/reports/monthly")
def monthly_report(year: int = Query(default_factory=lambda: date.today().year, ge=2000, le=2100),
                   month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
                   db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    totals = db.execute(text("""
      SELECT COALESCE(SUM(IF(transaction_type='income',amount,0)),0) AS income,
             COALESCE(SUM(IF(transaction_type='expense',amount,0)),0) AS expenses,COUNT(*) AS count
      FROM transactions WHERE user_id=:uid AND transaction_date>=:start AND transaction_date<:end
    """), {"uid": user.id, "start": start, "end": end}).mappings().one()
    categories = db.execute(text("""
      SELECT c.name AS category,SUM(t.amount) AS amount
      FROM transactions t JOIN categories c ON c.id=t.category_id
      WHERE t.user_id=:uid AND t.transaction_type='expense' AND t.transaction_date>=:start AND t.transaction_date<:end
      GROUP BY c.id,c.name ORDER BY amount DESC
    """), {"uid": user.id, "start": start, "end": end}).mappings().all()
    income, expenses = float(totals["income"]), float(totals["expenses"])
    return {"year": year, "month": month, "income": income, "expenses": expenses,
            "net_savings": income-expenses, "transaction_count": totals["count"],
            "categories": [{"category":r["category"],"amount":float(r["amount"])} for r in categories]}


@router.get("/reports/category")
def category_report(start_date: date | None = None, end_date: date | None = None,
                    db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if start_date and end_date and end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    start_date = start_date or date(date.today().year, 1, 1)
    end_date = end_date or date.today()
    rows = db.execute(text("""
      SELECT c.name AS category,SUM(t.amount) AS amount,COUNT(*) AS transaction_count,
             MAX(t.amount) AS largest_transaction
      FROM transactions t JOIN categories c ON c.id=t.category_id
      WHERE t.user_id=:uid AND t.transaction_type='expense' AND t.transaction_date BETWEEN :start AND :end
      GROUP BY c.id,c.name ORDER BY amount DESC
    """), {"uid":user.id,"start":start_date,"end":end_date}).mappings().all()
    return [{"category":r["category"],"amount":float(r["amount"]),"transaction_count":r["transaction_count"],
             "largest_transaction":float(r["largest_transaction"])} for r in rows]


@router.get("/reports/period")
def period_report(
    granularity: str = Query(default="monthly", pattern="^(daily|weekly|monthly|yearly)$"),
    start_date: date = Query(default_factory=lambda: date(date.today().year, 1, 1)),
    end_date: date = Query(default_factory=date.today),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    if end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    expressions = {
        "daily": ("MIN(DATE_FORMAT(transaction_date,'%Y-%m-%d'))", "DATE(transaction_date)"),
        "weekly": ("YEARWEEK(transaction_date,3)", "YEARWEEK(transaction_date,3)"),
        "monthly": ("MIN(DATE_FORMAT(transaction_date,'%Y-%m'))", "YEAR(transaction_date),MONTH(transaction_date)"),
        "yearly": ("YEAR(transaction_date)", "YEAR(transaction_date)"),
    }
    select_expr, group_expr = expressions[granularity]
    rows = db.execute(text(f"""
      SELECT {select_expr} AS period,
        SUM(CASE WHEN transaction_type='income' THEN amount ELSE 0 END) AS income,
        SUM(CASE WHEN transaction_type='expense' THEN amount ELSE 0 END) AS expenses,
        SUM(CASE WHEN transaction_type='income' THEN amount ELSE -amount END) AS net_savings,
        COUNT(*) AS transaction_count
      FROM transactions
      WHERE user_id=:uid AND transaction_date BETWEEN :start AND :end
      GROUP BY {group_expr} ORDER BY {group_expr}
    """), {"uid":user.id,"start":start_date,"end":end_date}).mappings().all()
    return [{"period":str(r["period"]),"income":float(r["income"]),"expenses":float(r["expenses"]),
             "net_savings":float(r["net_savings"]),"transaction_count":r["transaction_count"]} for r in rows]


@router.get("/reports/custom")
def custom_report(start_date: date, end_date: date, export: str = Query(default="json", pattern="^(json|csv)$"),
                  db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    rows = db.execute(_get_transaction_query(user.id).where(
        Transaction.transaction_date.between(start_date,end_date)).order_by(Transaction.transaction_date,Transaction.id)).all()
    items = [_transaction_dict(r) for r in rows]
    if export == "csv":
        stream = StringIO()
        writer = csv.DictWriter(stream, fieldnames=["id","transaction_date","description","transaction_type","category_name","amount","account_name","payment_method_name"])
        writer.writeheader()
        for item in items: writer.writerow({k:item.get(k) for k in writer.fieldnames})
        stream.seek(0)
        return StreamingResponse(iter([stream.getvalue()]), media_type="text/csv",
                                 headers={"Content-Disposition":f"attachment; filename=fintrack-{start_date}-{end_date}.csv"})
    return {"start_date":start_date,"end_date":end_date,"total":len(items),"items":items}


@router.get("/recurring-transactions")
def list_recurring(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(text("""
      SELECT r.id,r.description,r.amount,r.transaction_type,r.frequency,r.next_due_date,r.is_active,
             c.name AS category,a.name AS account
      FROM recurring_transactions r JOIN categories c ON c.id=r.category_id JOIN accounts a ON a.id=r.account_id
      WHERE r.user_id=:uid ORDER BY r.is_active DESC,r.next_due_date
    """), {"uid":user.id}).mappings().all()
    return [{**dict(r),"amount":float(r["amount"])} for r in rows]


@router.post("/recurring-transactions", status_code=status.HTTP_201_CREATED)
def create_recurring(payload: RecurringInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.next_due_date < payload.start_date:
        raise HTTPException(status_code=422, detail="Next due date cannot be before the start date")
    if payload.end_date and payload.end_date < payload.start_date:
        raise HTTPException(status_code=422, detail="End date cannot be before the start date")
    validate_transaction_references(db, user.id, payload.account_id, payload.category_id,
                                    payload.transaction_type, payload.payment_method_id)
    item = RecurringTransaction(user_id=user.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"message":"Recurring schedule created"}


@router.get("/goals")
def list_goals(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    goals = db.scalars(select(FinancialGoal).where(FinancialGoal.user_id == user.id).order_by(FinancialGoal.created_at.desc())).all()
    return [{"id":g.id,"name":g.name,"target_amount":float(g.target_amount),"saved_amount":float(g.saved_amount),
             "target_date":g.target_date,"status":g.status,"notes":g.notes,
             "completion_pct":min(100,round(float(g.saved_amount)/float(g.target_amount)*100,2)) if g.target_amount else 0}
            for g in goals]


@router.post("/goals", status_code=status.HTTP_201_CREATED)
def create_goal(payload: GoalInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.saved_amount > payload.target_amount:
        raise HTTPException(status_code=422, detail="Saved amount cannot exceed target amount")
    item = FinancialGoal(user_id=user.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return {"id":item.id,"message":"Goal created"}


@router.put("/goals/{goal_id}")
def update_goal(goal_id: int, payload: GoalInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(FinancialGoal).where(FinancialGoal.id == goal_id, FinancialGoal.user_id == user.id))
    if not item: raise HTTPException(status_code=404, detail="Goal not found")
    if payload.saved_amount > payload.target_amount:
        raise HTTPException(status_code=422, detail="Saved amount cannot exceed target amount")
    for key,value in payload.model_dump().items(): setattr(item,key,value)
    db.commit()
    return {"id":item.id,"message":"Goal updated"}
