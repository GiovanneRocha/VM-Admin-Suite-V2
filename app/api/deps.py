from fastapi import Header, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings
from app.db.session import get_db
from app.db import models
from app.security.auth import decode_token

async def api_key_auth(x_api_key: str | None = Header(default=None)):
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="API key inválida")

async def get_session() -> AsyncSession:
    async for s in get_db():
        yield s

async def get_current_user(authorization: str | None = Header(default=None), db: AsyncSession = Depends(get_session)) -> models.User:
    if not authorization or not authorization.lower().startswith('bearer '):
        raise HTTPException(status_code=401, detail='Bearer token ausente')
    token = authorization.split(' ', 1)[1]
    payload = decode_token(token)
    email = payload.get('sub')
    if not email:
        raise HTTPException(status_code=401, detail='Token inválido')
    res = await db.execute(select(models.User).where(models.User.email == email))
    user = res.scalar_one_or_none()
    if not user or not user.active:
        raise HTTPException(status_code=401, detail='Usuário inativo ou não encontrado')
    return user

class RoleRequired:
    def __init__(self, roles: list[str]):
        self.roles = roles
    def __call__(self, user: models.User = Depends(get_current_user)):
        if user.role not in self.roles:
            raise HTTPException(status_code=403, detail='Permissão negada')
        return user
