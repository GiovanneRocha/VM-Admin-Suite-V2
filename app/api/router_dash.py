from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date
from app.api.deps import get_session, api_key_auth
from app.db import models
from app.finance.cashflow import build_cashflow
from app.dashboards.cashflow_dash import cashflow_figure
from app.core.config import settings

router = APIRouter(prefix='/dash', tags=['dashboards'], dependencies=[Depends(api_key_auth)])

templates = Jinja2Templates(directory='templates')

@router.get('/cashflow')
async def dash_cashflow(request: Request, db: AsyncSession = Depends(get_session), start: str | None = None, end: str | None = None, group: str = 'day', include_po: bool = False):
    ap_res = await db.execute(select(models.InvoiceAP))
    ar_res = await db.execute(select(models.InvoiceAR))
    po_res = await db.execute(select(models.PurchaseOrder))
    ap = [{'due_date': i.due_date, 'amount': i.amount} for i in ap_res.scalars().all()]
    ar = [{'due_date': i.due_date, 'amount': i.amount} for i in ar_res.scalars().all()]
    po = [{'issue_date': p.issue_date, 'due_date': getattr(p, 'due_date', None) or p.issue_date, 'amount': p.amount} for p in po_res.scalars().all()]

    df = build_cashflow(ap, ar, group=group, include_po=include_po, po=po)

    # Filtro por intervalo (aplicado sobre index/date col)
    if start:
        df = df[df['date'] >= start]
    if end:
        df = df[df['date'] <= end]

    plot_html = cashflow_figure(df, title='Forecast de Caixa — Villares Metals')
    ctx = {
        'request': request,
        'title': 'Dashboard — Forecast de Caixa',
        'company_name': settings.company_name,
        'primary_color': settings.primary_color,
        'secondary_color': settings.secondary_color,
        'light_bg': settings.light_bg,
        'plot_html': plot_html,
        'start': start or '',
        'end': end or '',
        'group': group,
        'include_po': include_po,
    }
    return templates.TemplateResponse('cashflow.html', ctx)
