from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import AsyncSessionLocal
from app.db import models
from app.integrations.sap import get_client_from_env, map_po_to_internal, map_ap_to_internal, map_ar_to_internal
from loguru import logger

async def sync_sap(scope: str = 'all') -> dict:
    client = get_client_from_env()
    if not client:
        return {'ok': False, 'error': 'SAP credenciais/URL não configuradas'}

    out = {}
    async with AsyncSessionLocal() as db:
        # Suppliers: simples (on-demand) — aqui poderíamos mapear por tax_id
        if scope in ('po','all'):
            items = client.fetch(settings.sap_po_entity or 'A_PurchaseOrder', select=None, top=500)
            po_list = map_po_to_internal(items)
            for po in po_list:
                # supplier opcional
                supplier_id = None
                # upsert por number
                res = await db.execute(select(models.PurchaseOrder).where(models.PurchaseOrder.number==po['number']))
                obj = res.scalar_one_or_none()
                if not obj:
                    obj = models.PurchaseOrder(supplier_id=supplier_id, number=po['number'], amount=po['amount'], issue_date=po['issue_date'])
                    db.add(obj)
            await db.commit()
            out['po'] = len(po_list)

        if scope in ('ap','all'):
            items = client.fetch(settings.sap_ap_entity or 'A_Invoice', select=None, top=1000)
            ap_list = map_ap_to_internal(items)
            for inv in ap_list:
                res = await db.execute(select(models.InvoiceAP).where(models.InvoiceAP.number==inv['number']))
                obj = res.scalar_one_or_none()
                if not obj:
                    obj = models.InvoiceAP(supplier_id=None, po_id=None, number=inv['number'], due_date=inv['due_date'], amount=inv['amount'])
                    db.add(obj)
            await db.commit()
            out['ap'] = len(ap_list)

        if scope in ('ar','all'):
            items = client.fetch(settings.sap_ar_entity or 'A_BillingDocument', select=None, top=1000)
            ar_list = map_ar_to_internal(items)
            for inv in ar_list:
                res = await db.execute(select(models.InvoiceAR).where(models.InvoiceAR.number==inv['number']))
                obj = res.scalar_one_or_none()
                if not obj:
                    obj = models.InvoiceAR(customer_name=inv['customer_name'], number=inv['number'], due_date=inv['due_date'], amount=inv['amount'])
                    db.add(obj)
            await db.commit()
            out['ar'] = len(ar_list)

    logger.info(f"SAP sync concluído: {out}")
    return {'ok': True, **out}
