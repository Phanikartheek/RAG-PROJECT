from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/auth", tags=["auth"])


class AuthRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
async def register(payload: AuthRequest) -> dict:
    if len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")
    return {"email": payload.email, "role": "user", "status": "registered_in_development_store"}


@router.post("/login")
async def login(payload: AuthRequest) -> dict:
    if not payload.password:
        raise HTTPException(status_code=400, detail="Password is required.")
    return {
        "access_token": "development-token",
        "token_type": "bearer",
        "user": {"email": payload.email, "role": "user"},
    }
