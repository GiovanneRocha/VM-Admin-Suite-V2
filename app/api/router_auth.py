from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_session
from app.db import models
from app.security.auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix='/auth', tags=['auth'])

class RegisterReq(BaseModel):
    email: str
    name: str
    password: str
    role: str = 'viewer'

class LoginReq(BaseModel):
    email: str
    password: str

@router.post('/register')
async def register(req: RegisterReq, db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.User).where(models.User.email == req.email))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail='E-mail já cadastrado')
    user = models.User(email=req.email, name=req.name, hashed_password=hash_password(req.password), role=req.role)
    db.add(user)
    await db.commit()
    return {'ok': True}

@router.post('/login')
async def login(req: LoginReq, db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.User).where(models.User.email == req.email))
    user = res.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Credenciais inválidas')
    token = create_access_token({'sub': user.email, 'role': user.role})
    return {'access_token': token, 'token_type': 'bearer', 'role': user.role, 'name': user.name}
