from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from auth.utils import create_access_token, fake_users_db, verify_password

router = APIRouter(prefix="/auth", tags=["Auth"])


class Token(BaseModel):
    access_token: str
    token_type: str


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail={"error": "UNAUTHORIZED", "message": "Kullanıcı adı veya şifre hatalı."},
        )
    token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return Token(access_token=token, token_type="bearer")
