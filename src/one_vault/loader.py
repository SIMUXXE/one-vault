import json
import stat
from pathlib import Path
from typing import Optional

from pydantic import TypeAdapter, ValidationError

from .models import OrganizationConfig

_OrgListAdapter = TypeAdapter(list[OrganizationConfig])


class ConfigLoadError(Exception):
    """Errore nel caricamento/validazione del file di configurazione."""


_DEFAULT_SEARCH_PATHS: list[Path] = [
    Path("configs.json"),
    Path("config/configs.json"),
    Path("config/connections.json"),
    Path("/etc/one-vault/configs.json"),
    Path("/etc/one-vault/connections.json"),
]


def _find_config(path: str | Path | None) -> Path:
    """Se path è None, cerca in tutti i path di default e usa il primo trovato."""
    if path is not None:
        return Path(path)
    for candidate in _DEFAULT_SEARCH_PATHS:
        if candidate.exists():
            return candidate
    raise ConfigLoadError(
        f"Nessun file di configurazione trovato. "
        f"Creane uno in una delle posizioni: {', '.join(str(p) for p in _DEFAULT_SEARCH_PATHS)}"
    )


class ConfigFile:
    """
    Carica e valida un file JSON di configurazioni organizzative.
    Ogni istanza ricarica il file una sola volta e tiene i dati in memoria.

    Se path non viene fornito, cerca automaticamente in:
      - configs.json (CWD)
      - config/configs.json
      - config/connections.json
      - /etc/one-vault/configs.json
      - /etc/one-vault/connections.json
    """

    def __init__(self, path: str | Path | None = None):
        self._path = _find_config(path)
        self._configs: dict[int, OrganizationConfig] = {}
        self._load()

    def _check_permissions(self) -> None:
        # Su sistemi Unix, avvisa se il file è leggibile da altri utenti.
        if not self._path.exists():
            raise ConfigLoadError(f"File non trovato: {self._path}")

        mode = stat.S_IMODE(self._path.stat().st_mode)
        if mode & (stat.S_IRWXG | stat.S_IRWXO):
            import warnings
            warnings.warn(
                f"Il file {self._path} ha permessi troppo permissivi ({oct(mode)}). "
                "Consigliato: chmod 600.",
                stacklevel=2,
            )

    def _load(self) -> None:
        self._check_permissions()
        try:
            raw = self._path.read_text(encoding="utf-8")
        except OSError as e:
            raise ConfigLoadError(f"Impossibile leggere {self._path}: {e}") from e

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ConfigLoadError(f"JSON non valido in {self._path}: {e}") from e

        try:
            parsed = _OrgListAdapter.validate_python(data)
        except ValidationError as e:
            raise ConfigLoadError(f"Configurazione non valida: {e}") from e

        self._configs = {c.organization_id: c for c in parsed}

    def get(self, organization_id: int) -> Optional[OrganizationConfig]:
        return self._configs.get(organization_id)

    def get_or_raise(self, organization_id: int) -> OrganizationConfig:
        cfg = self.get(organization_id)
        if cfg is None:
            raise KeyError(f"Nessuna configurazione per organization_id={organization_id}")
        return cfg