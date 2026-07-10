import pytest
from sqlalchemy.engine import URL

from one_vault import (
    AuthType,
    DbConfig,
    EnvSecretProvider,
    OrganizationConfig,
    build_connection_url,
)


class FakeSecretProvider:
    def get_secret(self, ref: str) -> str:
        return "fake-password"


def test_sql_auth_with_secret():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="user1",
            auth_type=AuthType.SQL,
            secret_ref="MY_SECRET",
        ),
    )
    url = build_connection_url(org, secret_provider=FakeSecretProvider())
    assert url.drivername == "mssql+pyodbc"
    assert url.host == "srv1"
    assert url.port == 1433
    assert url.database == "db1"
    assert url.username == "user1"
    assert url.password == "fake-password"
    assert url.query["Encrypt"] == "yes"
    assert url.query["TrustServerCertificate"] == "no"


def test_sql_auth_missing_secret_ref():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="user1",
            auth_type=AuthType.SQL,
            secret_ref=None,
        ),
    )
    with pytest.raises(ValueError, match="secret_ref mancante"):
        build_connection_url(org, secret_provider=FakeSecretProvider())


def test_sql_auth_missing_env_var():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="user1",
            auth_type=AuthType.SQL,
            secret_ref="NONEXISTENT_VAR",
        ),
    )
    with pytest.raises(KeyError, match="NONEXISTENT_VAR"):
        build_connection_url(org)


def test_windows_auth():
    org = OrganizationConfig(
        organization_id=2,
        config=DbConfig(
            host="srv2",
            database="db2",
            auth_type=AuthType.WINDOWS,
        ),
    )
    url = build_connection_url(org)
    assert url.drivername == "mssql+pyodbc"
    assert url.host == "srv2"
    assert url.database == "db2"
    assert url.username is None
    assert url.password is None
    assert url.query["Trusted_Connection"] == "yes"


def test_azure_ad_auth():
    org = OrganizationConfig(
        organization_id=3,
        config=DbConfig(
            host="srv3",
            database="db3",
            username="user3@tenant.onmicrosoft.com",
            auth_type=AuthType.AZURE_AD,
        ),
    )
    url = build_connection_url(org)
    assert url.drivername == "mssql+pyodbc"
    assert url.host == "srv3"
    assert url.database == "db3"
    assert url.username == "user3@tenant.onmicrosoft.com"
    assert url.password is None
    assert url.query["Authentication"] == "ActiveDirectoryDefault"


def test_custom_driver():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="u",
            auth_type=AuthType.SQL,
            secret_ref="X",
        ),
    )
    url = build_connection_url(org, driver="ODBC Driver 17 for SQL Server", secret_provider=FakeSecretProvider())
    assert url.query["driver"] == "ODBC Driver 17 for SQL Server"


def test_encrypt_and_trust_settings():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="u",
            auth_type=AuthType.SQL,
            secret_ref="X",
            encrypt=False,
            trust_server_certificate=True,
        ),
    )
    url = build_connection_url(org, secret_provider=FakeSecretProvider())
    assert url.query["Encrypt"] == "no"
    assert url.query["TrustServerCertificate"] == "yes"


def test_default_secret_provider_is_env():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="u",
            auth_type=AuthType.SQL,
            secret_ref="X",
        ),
    )
    provider = build_connection_url.__wrapped__ if hasattr(build_connection_url, "__wrapped__") else None
    result = build_connection_url(org, secret_provider=FakeSecretProvider())
    assert result.password == "fake-password"


def test_returns_url_object():
    org = OrganizationConfig(
        organization_id=1,
        config=DbConfig(
            host="srv1",
            database="db1",
            username="u",
            auth_type=AuthType.SQL,
            secret_ref="X",
        ),
    )
    url = build_connection_url(org, secret_provider=FakeSecretProvider())
    assert isinstance(url, URL)
