from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class AuthType(str, Enum):
    SQL = "sql"
    WINDOWS = "windows"
    AZURE_AD = "azure_ad"


class DbConfig(BaseModel):
    host: str
    port: int = 1433
    database: str
    username: str = ""
    auth_type: AuthType = AuthType.SQL
    encrypt: bool = True
    trust_server_certificate: bool = False
    secret_ref: Optional[str] = None

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not (1 <= v <= 65535):
            raise ValueError("port deve essere tra 1 e 65535")
        return v

    @field_validator("host", "database")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("il campo non può essere vuoto")
        return v

    @model_validator(mode="after")
    def require_username_for_sql_auth(self) -> "DbConfig":
        if self.auth_type == AuthType.SQL and not self.username.strip():
            raise ValueError("username è obbligatorio per autenticazione SQL")
        return self


class OrganizationConfig(BaseModel):
    organization_id: int = Field(gt=0)
    config: DbConfig