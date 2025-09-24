from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_session, api_key_auth, RoleRequired
from app.db import models

router = APIRouter(prefix='/invoices', tags=['invoices'], dependencies=[Depends(api_key_auth)])

class InvoiceAPIn(BaseModel):
    supplier_id: int
    po_id: int | None = None
    number: str
    due_date: str
    amount: float

class InvoiceARIn(BaseModel):
    customer_name: str
    number: str
    due_date: str
    amount: float

@router.post('/ap', dependencies=[Depends(RoleRequired(['admin','manager','analyst']))])
async def create_ap(data: InvoiceAPIn, db: AsyncSession = Depends(get_session)):
    sres = await db.execute(select(models.Supplier).where(models.Supplier.id==data.supplier_id))
    if not sres.scalar_one_or_none():
        raise HTTPException(status_code=404, detail='Fornecedor não encontrado')
    res = await db.execute(select(models.InvoiceAP).where(models.InvoiceAP.number==data.number))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail='Fatura AP já existe')
    inv = models.InvoiceAP(**data.model_dump())
    db.add(inv)
    await db.commit()
    await db.refresh(inv)
    return {'id': inv.id}

@router.post('/ar', dependencies=[Depends(RoleRequired(['admin','manager','analyst']))])
async def create_ar(data: InvoiceARIn, db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.InvoiceAR).where(models.InvoiceAR.number==data.number))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail='Fatura AR já existe')
    inv = models.InvoiceAR(**data.model_dump())
    db.add(inv)
    await db.commit()
    await db.refresh(inv)
    return {'id': inv.id}

@router.get('/ap')
async def list_ap(db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.InvoiceAP))
    return [{
        'id': i.id, 'supplier_id': i.supplier_id, 'po_id': i.po_id, 'number': i.number,
        'due_date': i.due_date, 'amount': i.amount, 'status': i.status
    } for i in res.scalars().all()]

@router.get('/ar')
async def list_ar(db: AsyncSession = Depends(get_session)):
    res = await db.execute(select(models.InvoiceAR))
    return [{
        'id': i.id, 'customer_name': i.customer_name, 'number': i.number,
        'due_date': i.due_date, 'amount': i.amount, 'status': i.status
    } for i in res.scalars().all()]
