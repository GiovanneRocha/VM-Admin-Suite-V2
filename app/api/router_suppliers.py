from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_session, api_key_auth, RoleRequired
from app.db import models

router = APIRouter(prefix='/suppliers', tags=['suppliers'], dependencies=[Depends(api_key_auth)])

class SupplierIn(BaseModel):
    name: str
    tax_id: str
    email: str

@router.post('', dependencies=[Depends(RoleRequired(['admin','manager','analyst']))])
async def create_supplier(data: SupplierIn, db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.Supplier).where((models.Supplier.name==data.name) | (models.Supplier.tax_id==data.tax_id)))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail='Fornecedor já existe')
    s = models.Supplier(name=data.name, tax_id=data.tax_id, email=data.email)
    db.add(s)
    await db.commit()
    await db.refresh(s)
    return {'id': s.id, 'name': s.name}

@router.get('')
async def list_suppliers(db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.Supplier).order_by(models.Supplier.name))
    return [{'id': s.id, 'name': s.name, 'tax_id': s.tax_id, 'email': s.email} for s in res.scalars().all()]
