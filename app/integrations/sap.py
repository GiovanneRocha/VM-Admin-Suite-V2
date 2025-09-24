from __future__ import annotations
import requests
from typing import Any, Dict, List, Optional
from app.core.config import settings
from loguru import logger

class SAPODataClient:
    def __init__(self, base_url: str, username: str, password: str, client: str | None = None):
        self.base_url = base_url.rstrip('/')
        self.auth = (username, password)
        self.client = client
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({'Accept': 'application/json'})

    def _url(self, entity: str) -> str:
        url = f"{self.base_url}/{entity}"
        if self.client:
            sep = '&' if '?' in url else '?'
            url = f"{url}{sep}sap-client={self.client}"
        return url

    def fetch(self, entity: str, select: Optional[str] = None, top: int | None = None) -> List[Dict[str, Any]]:
        url = self._url(entity)
        params = {}
        if select:
            params['$select'] = select
        if top:
            params['$top'] = top
        logger.info(f"SAP GET {url} params={params}")
        r = self.session.get(url, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
        # Padrão OData v2: {'d': {'results': [...]}}
        if isinstance(data, dict) and 'd' in data and 'results' in data['d']:
            return data['d']['results']
        # OData v4: {'value': [...]}
        if isinstance(data, dict) and 'value' in data:
            return data['value']
        return []


def map_po_to_internal(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    mapped = []
    for it in items:
        mapped.append({
            'number': it.get('PurchaseOrder') or it.get('PurchasingDocument') or str(it.get('PO_NUMBER', '')),
            'amount': float(it.get('TotalNetAmount') or it.get('NET_VALUE', 0)) or 0.0,
            'issue_date': (it.get('CreationDate') or it.get('DOC_DATE') or '2025-01-01'),
            'due_date': it.get('DeliveryDate') or it.get('DELIV_DATE') or it.get('CreationDate') or '2025-01-15'
        })
    return mapped


def map_ap_to_internal(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    mapped = []
    for it in items:
        mapped.append({
            'number': it.get('InvoiceDocument') or it.get('BELNR') or str(it.get('DOC_NO', '')),
            'due_date': it.get('DueCalculationBaseDate') or it.get('ZFBDT') or it.get('POSTING_DATE') or '2025-01-20',
            'amount': float(it.get('TotalNetAmount') or it.get('WRBTR') or it.get('AMOUNT', 0)) or 0.0,
            'supplier_tax_id': it.get('Supplier') or it.get('LIFNR') or ''
        })
    return mapped


def map_ar_to_internal(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    mapped = []
    for it in items:
        mapped.append({
            'number': it.get('BillingDocument') or it.get('BELNR') or str(it.get('DOC_NO', '')),
            'due_date': it.get('BillingDocumentDate') or it.get('FKDAT') or it.get('POSTING_DATE') or '2025-01-20',
            'amount': float(it.get('TotalNetAmount') or it.get('WRBTR') or it.get('AMOUNT', 0)) or 0.0,
            'customer_name': it.get('SoldToParty') or it.get('KUNNR') or 'Cliente SAP'
        })
    return mapped


def get_client_from_env() -> Optional[SAPODataClient]:
    if not settings.sap_base_url or not settings.sap_username or not settings.sap_password:
        return None
    return SAPODataClient(settings.sap_base_url, settings.sap_username, settings.sap_password, settings.sap_client)
