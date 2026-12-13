from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (Boolean, CHAR, CheckConstraint, Date, DateTime, Enum, ForeignKey,
                         Index, JSON, Numeric, String, TIMESTAMP, UniqueConstraint, func)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.session import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp(), nullable=False)


class User(TimestampMixin, Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), default="INR", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    accounts: Mapped[list["Account"]] = relationship(back_populates="user")


class Account(TimestampMixin, Base):
    __tablename__ = "accounts"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_accounts_user_name"),
        CheckConstraint("opening_balance >= 0", name="chk_accounts_opening_balance"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    account_type: Mapped[str] = mapped_column(Enum("cash","bank","savings","credit_card","investment","other"), default="bank")
    opening_balance: Mapped[Decimal] = mapped_column(Numeric(12,2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), default="INR", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    user: Mapped[User] = relationship(back_populates="accounts")


class Category(TimestampMixin, Base):
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("user_id", "name", "category_type", name="uq_categories_user_name_type"),
        CheckConstraint("color REGEXP '^#[0-9A-Fa-f]{6}$'", name="chk_categories_color"),
        Index("idx_categories_type", "category_type"),
        Index("idx_categories_user_type", "user_id", "category_type"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    category_type: Mapped[str] = mapped_column(Enum("income","expense"), nullable=False)
    icon: Mapped[str] = mapped_column(String(50), default="circle-dollar-sign")
    color: Mapped[str] = mapped_column(CHAR(7), default="#64748b")
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class PaymentMethod(Base):
    __tablename__ = "payment_methods"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_payment_methods_user_name"),
        Index("idx_payment_methods_user", "user_id"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    method_type: Mapped[str] = mapped_column(Enum("cash","debit_card","credit_card","upi","net_banking","wallet","other"), nullable=False)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), nullable=False)


class Transaction(TimestampMixin, Base):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount > 0", name="chk_transactions_amount"),
        UniqueConstraint("user_id", "reference_code", name="uq_transactions_reference"),
        Index("idx_transactions_user_date", "user_id", "transaction_date"),
        Index("idx_transactions_user_type_date", "user_id", "transaction_type", "transaction_date"),
        Index("idx_transactions_user_category_date", "user_id", "category_id", "transaction_date"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="RESTRICT"), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False)
    payment_method_id: Mapped[int | None] = mapped_column(ForeignKey("payment_methods.id", ondelete="SET NULL"))
    transaction_type: Mapped[str] = mapped_column(Enum("income","expense"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    reference_code: Mapped[str | None] = mapped_column(String(80))
    category: Mapped[Category] = relationship()
    account: Mapped[Account] = relationship()
    payment_method: Mapped[PaymentMethod | None] = relationship()


class Budget(TimestampMixin, Base):
    __tablename__ = "budgets"
    __table_args__ = (
        CheckConstraint("amount > 0", name="chk_budgets_amount"),
        CheckConstraint("period_end >= period_start", name="chk_budgets_period"),
        CheckConstraint("alert_threshold BETWEEN 1 AND 100", name="chk_budgets_threshold"),
        Index("idx_budgets_user_period", "user_id", "period_start", "period_end"),
        Index("idx_budgets_user_category_period", "user_id", "category_id", "period_start"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    alert_threshold: Mapped[Decimal] = mapped_column(Numeric(5,2), default=80, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(255))
    category: Mapped[Category | None] = relationship()


class RecurringTransaction(TimestampMixin, Base):
    __tablename__ = "recurring_transactions"
    __table_args__ = (
        CheckConstraint("amount > 0", name="chk_recurring_amount"),
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="chk_recurring_dates"),
        Index("idx_recurring_user_due", "user_id", "is_active", "next_due_date"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="RESTRICT"), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False)
    payment_method_id: Mapped[int | None] = mapped_column(ForeignKey("payment_methods.id", ondelete="SET NULL"))
    transaction_type: Mapped[str] = mapped_column(Enum("income","expense"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    frequency: Mapped[str] = mapped_column(Enum("weekly","monthly","yearly"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    next_due_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_generated_at: Mapped[datetime | None] = mapped_column(DateTime)


class FinancialGoal(TimestampMixin, Base):
    __tablename__ = "financial_goals"
    __table_args__ = (
        CheckConstraint("target_amount > 0", name="chk_goals_target"),
        CheckConstraint("saved_amount >= 0", name="chk_goals_saved"),
        Index("idx_goals_user_status", "user_id", "status"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    target_amount: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False)
    saved_amount: Mapped[Decimal] = mapped_column(Numeric(12,2), default=0, nullable=False)
    target_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(Enum("active","completed","paused","cancelled"), default="active", nullable=False)
    notes: Mapped[str | None] = mapped_column(String(500))


class TransactionAuditLog(Base):
    __tablename__ = "transaction_audit_logs"
    __table_args__ = (
        Index("idx_audit_user_changed", "user_id", "changed_at"),
        Index("idx_audit_transaction", "transaction_id"),
    )
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    transaction_id: Mapped[int | None] = mapped_column(ForeignKey("transactions.id", ondelete="SET NULL"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(Enum("INSERT","UPDATE","DELETE"), nullable=False)
    old_values: Mapped[dict | None] = mapped_column(JSON)
    new_values: Mapped[dict | None] = mapped_column(JSON)
    changed_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), nullable=False)
