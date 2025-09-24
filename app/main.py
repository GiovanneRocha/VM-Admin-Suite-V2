from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.db.session import init_db
from app.api.router_health import router as health_router
from app.api.router_auth import router as auth_router
from app.api.router_suppliers import router as suppliers_router
from app.api.router_po import router as po_router
from app.api.router_invoices import router as invoices_router
from app.api.router_finance import router as finance_router
from app.api.router_dash import router as dash_router
from app.api.router_integrations import router as integrations_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title='VM Admin Suite', version='0.2.0', lifespan=lifespan)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(suppliers_router)
app.include_router(po_router)
app.include_router(invoices_router)
app.include_router(finance_router)
app.include_router(dash_router)
app.include_router(integrations_router)
