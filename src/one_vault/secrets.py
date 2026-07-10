import os
import re
from pathlib import Path
from typing import Protocol


class SecretProvider(Protocol):
    def get_secret(self, ref: str) -> str: ...


_DEFAULT_ENV_PATHS: list[Path] = [
    Path(".env"),
    Path("secrets.env"),
    Path("config/.env"),
    Path("config/secrets.env"),
    Path("/etc/one-vault/.env"),
    Path("/etc/one-vault/secrets.env"),
]


def load_env_file(path: str | Path | None = None) -> None:
    """Carica un file .env in os.environ.

    Se path è None, cerca automaticamente in ordine:
      - .env
      - secrets.env
      - config/.env
      - config/secrets.env
      - /etc/one-vault/.env
      - /etc/one-vault/secrets.env

    Il primo trovato viene caricato. Se nessuno esiste, non fa nulla.
    """
    if path is not None:
        candidates = [Path(path)]
    else:
        candidates = _DEFAULT_ENV_PATHS

    for candidate in candidates:
        if candidate.exists():
            _do_load(candidate)
            return

    if path is None:
        import warnings
        warnings.warn(
            f"Nessun file .env trovato. Cercato in: {', '.join(str(p) for p in _DEFAULT_ENV_PATHS)}",
            stacklevel=2,
        )


def _do_load(path: Path) -> None:
    """Legge e carica un file .env."""
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)=(.*)$', line)
        if match:
            key, value = match.group(1), match.group(2)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            os.environ.setdefault(key, value)


class EnvSecretProvider:
    """Legge la password da una variabile d'ambiente.

    Se auto_load=True (default), carica automaticamente il file .env
    dalle posizioni di default alla prima istanza creata.
    """

    _loaded: bool = False

    def __init__(self, auto_load: bool = True):
        if auto_load and not EnvSecretProvider._loaded:
            load_env_file()
            EnvSecretProvider._loaded = True

    def get_secret(self, ref: str) -> str:
        value = os.environ.get(ref)
        if value is None:
            raise KeyError(f"Variabile d'ambiente '{ref}' non impostata")
        return value