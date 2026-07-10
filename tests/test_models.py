import pytest
from pydantic import ValidationError

from one_vault import AuthType, DbConfig, OrganizationConfig


class TestDbConfig:
    def test_default_port(self):
        cfg = DbConfig(host="h", database="d", username="u", auth_type=AuthType.SQL, secret_ref="S")
        assert cfg.port == 1433

    def test_port_out_of_range(self):
        with pytest.raises(ValidationError):
            DbConfig(host="h", database="d", port=99999)

    def test_port_zero(self):
        with pytest.raises(ValidationError):
            DbConfig(host="h", database="d", port=0)

    def test_empty_host(self):
        with pytest.raises(ValidationError):
            DbConfig(host="  ", database="d")

    def test_empty_database(self):
        with pytest.raises(ValidationError):
            DbConfig(host="h", database="")

    def test_sql_auth_requires_username(self):
        with pytest.raises(ValidationError, match="username è obbligatorio"):
            DbConfig(host="h", database="d", auth_type=AuthType.SQL)

    def test_windows_auth_allows_empty_username(self):
        cfg = DbConfig(host="h", database="d", auth_type=AuthType.WINDOWS)
        assert cfg.username == ""

    def test_azure_ad_auth_allows_empty_username(self):
        cfg = DbConfig(host="h", database="d", auth_type=AuthType.AZURE_AD)
        assert cfg.username == ""

    def test_auth_type_default_sql(self):
        cfg = DbConfig(host="h", database="d", username="u", secret_ref="S")
        assert cfg.auth_type == AuthType.SQL

    def test_encrypt_default_true(self):
        cfg = DbConfig(host="h", database="d", username="u", secret_ref="S")
        assert cfg.encrypt is True

    def test_trust_server_certificate_default_false(self):
        cfg = DbConfig(host="h", database="d", username="u", secret_ref="S")
        assert cfg.trust_server_certificate is False


class TestOrganizationConfig:
    def test_valid(self):
        org = OrganizationConfig(
            organization_id=42,
            config=DbConfig(host="h", database="d", username="u", secret_ref="S"),
        )
        assert org.organization_id == 42
        assert org.config.host == "h"

    def test_org_id_must_be_positive(self):
        with pytest.raises(ValidationError):
            OrganizationConfig(
                organization_id=0,
                config=DbConfig(host="h", database="d", username="u", secret_ref="S"),
            )
