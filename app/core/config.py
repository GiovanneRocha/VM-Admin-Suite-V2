from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    company_name: str = Field(default='Villares Metals', alias='COMPANY_NAME')
    primary_color: str = Field(default='#045494', alias='PRIMARY_COLOR')
    secondary_color: str = Field(default='#387db4', alias='SECONDARY_COLOR')
    accent_color: str = Field(default='#7caccc', alias='ACCENT_COLOR')
    light_bg: str = Field(default='#d6e2ed', alias='LIGHT_BG')

    api_key: str = Field(default='vm-admin-api', alias='API_KEY')
    secret_key: str = Field(default='change-me', alias='SECRET_KEY')
    algorithm: str = Field(default='HS256', alias='ALGORITHM')
    access_token_expire_minutes: int = Field(default=480, alias='ACCESS_TOKEN_EXPIRE_MINUTES')

    database_url: str = Field(default='sqlite+aiosqlite:///./vm_admin.db', alias='DATABASE_URL')
    broker_url: str = Field(default='redis://localhost:6379/0', alias='BROKER_URL')
    result_backend: str = Field(default='redis://localhost:6379/1', alias='RESULT_BACKEND')
    use_celery: bool = Field(default=False, alias='USE_CELERY')

    storage_backend: str = Field(default='local', alias='STORAGE_BACKEND')
    s3_endpoint: str | None = Field(default=None, alias='S3_ENDPOINT')
    s3_region: str | None = Field(default=None, alias='S3_REGION')
    s3_bucket: str | None = Field(default=None, alias='S3_BUCKET')
    aws_access_key_id: str | None = Field(default=None, alias='AWS_ACCESS_KEY_ID')
    aws_secret_access_key: str | None = Field(default=None, alias='AWS_SECRET_ACCESS_KEY')

    sap_base_url: str | None = Field(default=None, alias='SAP_BASE_URL')
    sap_client: str | None = Field(default=None, alias='SAP_CLIENT')
    sap_username: str | None = Field(default=None, alias='SAP_USERNAME')
    sap_password: str | None = Field(default=None, alias='SAP_PASSWORD')
    sap_po_entity: str | None = Field(default='A_PurchaseOrder', alias='SAP_PO_ENTITY')
    sap_ap_entity: str | None = Field(default='A_Invoice', alias='SAP_AP_ENTITY')
    sap_ar_entity: str | None = Field(default='A_BillingDocument', alias='SAP_AR_ENTITY')

    class Config:
        env_file = '.env'
        extra = 'ignore'

settings = Settings()
