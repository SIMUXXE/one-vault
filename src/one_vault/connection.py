from sqlalchemy.engine import URL

from .models import AuthType, OrganizationConfig
from .secrets import EnvSecretProvider, SecretProvider


def build_connection_url(
    org_config: OrganizationConfig,
    secret_provider: SecretProvider | None = None,
    driver: str = "ODBC Driver 18 for SQL Server",
) -> URL:
    """
    Costruisce un oggetto URL di SQLAlchemy (non una stringa concatenata a mano:
    questo evita problemi di escaping/injection nei parametri).
    """
    cfg = org_config.config
    secret_provider = secret_provider or EnvSecretProvider()

    query = {
        "driver": driver,
        "Encrypt": "yes" if cfg.encrypt else "no",
        "TrustServerCertificate": "yes" if cfg.trust_server_certificate else "no",
    }

    if cfg.auth_type == AuthType.WINDOWS:
        query["Trusted_Connection"] = "yes"
        return URL.create(
            "mssql+pyodbc",
            host=cfg.host,
            port=cfg.port,
            database=cfg.database,
            query=query,
        )

    if cfg.auth_type == AuthType.SQL:
        if not cfg.secret_ref:
            raise ValueError("secret_ref mancante per autenticazione SQL")
        password = secret_provider.get_secret(cfg.secret_ref)
        return URL.create(
            "mssql+pyodbc",
            username=cfg.username,
            password=password,
            host=cfg.host,
            port=cfg.port,
            database=cfg.database,
            query=query,
        )

    if cfg.auth_type == AuthType.AZURE_AD:
        query["Authentication"] = "ActiveDirectoryDefault"
        return URL.create(
            "mssql+pyodbc",
            username=cfg.username,
            host=cfg.host,
            port=cfg.port,
            database=cfg.database,
            query=query,
        )

    raise ValueError(f"auth_type non supportato: {cfg.auth_type}")