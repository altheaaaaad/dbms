import hashlib
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ..auth import create_access_token, create_refresh_token, verify_password
from ..database import get_db
from ..dependencies import get_current_user
from ..models import RefreshToken, User
from ..roles import Role
from ..schemas import LoginRequest, RefreshRequest, TokenPair, UserPublic

router = APIRouter(prefix="/auth", tags=["auth"])


def _issue_tokens(user: User, db: Session) -> TokenPair:
    access_token = create_access_token({"sub": user.id, "role": user.role})
    refresh_token, token_hash, expires = create_refresh_token()
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires,
            revoked=False,
        )
    )
    db.commit()
    return TokenPair(access_token=access_token, refresh_token=refresh_token)


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    statement = select(User).where(User.email == email)
    user = db.exec(statement).first()
    if not user or not verify_password(payload.password, user.hashed_password) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return _issue_tokens(user, db)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(payload.refresh_token.encode()).hexdigest()
    now = datetime.utcnow()

    statement = (
        select(RefreshToken, User)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked.is_(False),
            RefreshToken.expires_at > now,
        )
        .join(User, User.id == RefreshToken.user_id)
    )
    row = db.exec(statement).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

    stored_refresh, user = row
    stored_refresh.revoked = True
    db.add(stored_refresh)
    db.commit()

    return _issue_tokens(user, db)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(payload.refresh_token.encode()).hexdigest()
    statement = select(RefreshToken).where(RefreshToken.token_hash == token_hash, RefreshToken.revoked.is_(False))
    token_row = db.exec(statement).first()
    if token_row:
        token_row.revoked = True
        db.add(token_row)
        db.commit()


@router.get("/me", response_model=UserPublic)
def me(current_user=Depends(get_current_user)):
    return UserPublic(
        id=current_user["id"],
        email=current_user["email"],
        role=current_user["role"],
        department_id=current_user.get("department_id"),
    )
