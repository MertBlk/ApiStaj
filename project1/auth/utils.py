from __future__ import annotations

from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from core.config import settings


@dataclass
class UserInfo:
    username: str
    role: str

# ---------------------------------------------------------------------------
# Sahte kullanıcı veritabanı  (şifre: "secret")
# ---------------------------------------------------------------------------

fake_users_db: dict[str, dict] = {
    "admin": {
        "username": "admin",
        "role": "admin",          # admin: her şeyi yapabilir
        "hashed_password": "$2b$12$Q/TBVGdI1zF3zgVOzuLpKu286z/fWcUo/Vw/bwPIV6hiskvGQ7W.O",
    },
    "user": {
        "username": "user",
        "role": "user",           # user: silme ve listeleme yapamaz
        "hashed_password": "$2b$12$Q/TBVGdI1zF3zgVOzuLpKu286z/fWcUo/Vw/bwPIV6hiskvGQ7W.O",
    },
}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# ---------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------------------

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> UserInfo:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str | None = payload.get("sub")
        role: str | None = payload.get("role")
        if username is None or role is None:
            raise HTTPException(
                status_code=401,
                detail={"error": "UNAUTHORIZED", "message": "Geçersiz token."},
            )
        return UserInfo(username=username, role=role)
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail={"error": "UNAUTHORIZED", "message": "Token doğrulanamadı."},
        )


def require_role(*roles: str):
    """Belirtilen rollerden birine sahip olmayan kullanıcıyı reddeder."""
    def dependency(current_user: UserInfo = Depends(get_current_user)) -> UserInfo:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=403,
                detail={
                    "error": "FORBIDDEN",
                    "message": f"Bu işlem için '{', '.join(roles)}' rolü gerekli.",
                },
            )
        return current_user
    return dependency
