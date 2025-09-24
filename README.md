# VM Admin Suite (Python) — Villares Metals — v2

**Novidades desta versão**
- 📊 **Dashboards interativos** (Plotly) — foco em **Forecast de Caixa**
- 🔗 **Integração SAP (OData)**: sincronização de POs, AP e AR (com Celery opcional)
- 🧭 Filtros no dashboard: período, granularidade (dia/semana/mês), projeção de POs

## Como rodar (local)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
make init-db
make run
# http://localhost:8001/docs
# Dashboards: http://localhost:8001/dash/cashflow
```

## Integração SAP (OData)
1. Ajuste variáveis no `.env` (`SAP_BASE_URL`, `SAP_USERNAME`, `SAP_PASSWORD`, `SAP_CLIENT`, entities).
2. Dispare sync manual:
```bash
curl -X POST http://localhost:8001/integrations/sap/sync   -H "X-API-Key: vm-admin-api" -H "Authorization: Bearer <TOKEN>"   -H "Content-Type: application/json" -d '{"scope":"all"}'
```
3. (Opcional) Ative `USE_CELERY=true` e agende jobs.

## Dashboard — Forecast de Caixa
- Rota: `/dash/cashflow`
- Parâmetros: `start`, `end`, `group` (day|week|month), `include_po=true|false` (projeta POs como saídas)
- Baixo acoplamento: o gráfico é gerado server-side (Plotly) e renderizado no template.

## Segurança
- `X-API-Key` + JWT (bearer). RBAC por função.

## Observações
- Endpoints SAP e mapeamentos variam por implantação. Este projeto inclui um cliente OData **genérico** pronto para ajustes.
