from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.entities import Account, Category, PaymentMethod


def validate_transaction_references(db: Session, user_id: int, account_id: int, category_id: int,
                                    transaction_type: str, payment_method_id: int | None) -> None:
    account = db.scalar(select(Account).where(Account.id == account_id, Account.user_id == user_id, Account.is_active.is_(True)))
    if not account:
        raise HTTPException(status_code=422, detail="Account does not belong to the authenticated user or is inactive")
    category = db.scalar(select(Category).where(Category.id == category_id,
                                (Category.user_id.is_(None)) | (Category.user_id == user_id)))
    if not category or category.category_type != transaction_type:
        raise HTTPException(status_code=422, detail="Choose a valid category matching the transaction type")
    if payment_method_id is not None:
        method = db.scalar(select(PaymentMethod).where(PaymentMethod.id == payment_method_id,
                                   (PaymentMethod.user_id.is_(None)) | (PaymentMethod.user_id == user_id)))
        if not method:
            raise HTTPException(status_code=422, detail="Payment method is not available to this user")


def validate_budget_category(db: Session, user_id: int, category_id: int | None) -> None:
    if category_id is None:
        return
    category = db.scalar(select(Category).where(Category.id == category_id,
                                Category.category_type == "expense",
                                (Category.user_id.is_(None)) | (Category.user_id == user_id)))
    if not category:
        raise HTTPException(status_code=422, detail="Budget category must be an available expense category")
