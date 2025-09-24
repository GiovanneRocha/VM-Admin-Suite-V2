from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_session, api_key_auth, RoleRequired
from app.db import models

router = APIRouter(prefix='/po', tags=['purchase_orders'], dependencies=[Depends(api_key_auth)])

class POIn(BaseModel):
    supplier_id: int
    number: str
    amount: float
    issue_date: str

@router.post('', dependencies=[Depends(RoleRequired(['admin','manager','analyst']))])
async def create_po(data: POIn, db: AsyncSession = Depends(get_session)):
    sres = await db.execute(select(models.Supplier).where(models.Supplier.id==data.supplier_id))
    if not sres.scalar_one_or_none():
        raise HTTPException(status_code=404, detail='Fornecedor não encontrado')
    res = await db.execute(select(models.PurchaseOrder).where(models.PurchaseOrder.number==data.number))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail='PO já existe')
    po = models.PurchaseOrder(supplier_id=data.supplier_id, number=data.number, amount=data.amount, issue_date=data.issue_date)
    db.add(po)
    await db.commit()
    await db.refresh(po)
    return {'id': po.id, 'number': po.number}

@router.get('')
async def list_po(db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.PurchaseOrder).order_by(models.PurchaseOrder.issue_date.desc()))
    return [{
        'id': p.id, 'number': p.number, 'supplier_id': p.supplier_id, 'amount': p.amount,
        'issue_date': p.issue_date, 'status': p.status
    } for p in res.scalars().all()]
