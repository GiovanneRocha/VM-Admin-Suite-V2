from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.deps import api_key_auth, RoleRequired
from app.services.tasks import sync_sap

router = APIRouter(prefix='/integrations/sap', tags=['integrations'], dependencies=[Depends(api_key_auth)])

class SyncReq(BaseModel):
    scope: str = 'all'  # all|po|ap|ar

@router.post('/sync', dependencies=[Depends(RoleRequired(['admin','manager']))])
async def sync(req: SyncReq):
    res = await sync_sap(scope=req.scope)
    return res
