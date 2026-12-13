import secrets
from decimal import Decimal
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import decode_access_token, hash_password
from app.database.session import get_db
from app.models.entities import Account, User

bearer_scheme = HTTPBearer(auto_error=False)


def _get_or_create_anonymous_user(db: Session) -> User:
    email = settings.anonymous_user_email.lower()
    user = db.scalar(select(User).where(User.email == email))
    if user:
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                                detail="The shared workspace user is inactive")
        return user

    user = User(full_name="FinTrack Shared Workspace", email=email,
                password_hash=hash_password(secrets.token_urlsafe(32)), currency="INR")
    db.add(user)
    try:
        db.flush()
        db.add(Account(user_id=user.id, name="Shared workspace", account_type="bank",
                       opening_balance=Decimal("0.00"), currency=user.currency))
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        user = db.scalar(select(User).where(User.email == email))
        if user and user.is_active:
            return user
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="Could not initialize the shared workspace")
    return user


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
                     db: Session = Depends(get_db)) -> User:
    if settings.auth_mode == "anonymous":
        return _get_or_create_anonymous_user(db)
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required",
                            headers={"WWW-Authenticate": "Bearer"})
    subject = decode_access_token(credentials.credentials)
    if not subject or not subject.isdigit():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token",
                            headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, int(subject))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not active")
    return user
