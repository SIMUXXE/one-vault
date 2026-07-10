import json
import os

import pytest

from one_vault import ConfigFile, build_connection_url


@pytest.fixture
def sample_file(tmp_path):
    data = [
        {
            "organization_id": 3,
            "config": {
                "host": "localhost",
                "port": 1433,
                "database": "TestDB",
                "username": "svc_test",
                "auth_type": "sql",
                "secret_ref": "TEST_DB_PASSWORD",
            }
        }
    ]
    path = tmp_path / "configs.json"
    path.write_text(json.dumps(data))
    path.chmod(0o600)
    return path


def test_load_and_get(sample_file):
    cfg = ConfigFile(sample_file)
    org = cfg.get_or_raise(3)
    assert org.config.host == "localhost"


def test_missing_org_raises(sample_file):
    cfg = ConfigFile(sample_file)
    with pytest.raises(KeyError):
        cfg.get_or_raise(999)


def test_build_url(sample_file, monkeypatch):
    monkeypatch.setenv("TEST_DB_PASSWORD", "s3cret")
    cfg = ConfigFile(sample_file)
    org = cfg.get_or_raise(3)
    url = build_connection_url(org)
    assert url.host == "localhost"
    assert url.password == "s3cret"