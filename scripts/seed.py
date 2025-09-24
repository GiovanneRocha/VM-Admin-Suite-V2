import argparse, asyncio
from sqlalchemy import select
from app.db.session import init_db, AsyncSessionLocal
from app.db import models
from app.security.auth import hash_password

parser = argparse.ArgumentParser()
parser.add_argument('--init-db', action='store_true')

async def seed():
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(models.User).where(models.User.email=='admin@vm.com'))
        if not res.scalar_one_or_none():
            db.add(models.User(email='admin@vm.com', name='Admin', hashed_password=hash_password('admin123'), role='admin'))
        # Demo entries
        res = await db.execute(select(models.Supplier).where(models.Supplier.name=='Fornecedor A'))
        if not res.scalar_one_or_none():
            db.add(models.Supplier(name='Fornecedor A', tax_id='00.000.000/0001-00', email='contato@fa.com'))
        res = await db.execute(select(models.InvoiceAP).where(models.InvoiceAP.number=='NF-1001'))
        if not res.scalar_one_or_none():
            db.add(models.InvoiceAP(supplier_id=1, po_id=None, number='NF-1001', due_date='2025-10-10', amount=15000))
        res = await db.execute(select(models.InvoiceAR).where(models.InvoiceAR.number=='NFR-2001'))
        if not res.scalar_one_or_none():
            db.add(models.InvoiceAR(customer_name='Cliente X', number='NFR-2001', due_date='2025-10-05', amount=22000))
        await db.commit()
    print('Seed concluído: admin@vm.com / admin123 + dados demo')

if __name__ == '__main__':
    args = parser.parse_args()
    if args.init_db:
        asyncio.run(init_db())
    asyncio.run(seed())
