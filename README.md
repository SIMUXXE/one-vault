# one-vault

Libreria Python per la gestione centralizzata di configurazioni di connessione a database SQL Server multi-organizzazione.

Carica file JSON di configurazione, li valida con Pydantic, risolve i segreti da variabili d'ambiente e costruisce URL di connessione SQLAlchemy per MSSQL+pyodbc.

## Autenticazioni supportate

- **SQL** — username/password (password risolta da variabile d'ambiente)
- **Windows** — Trusted Connection (autenticazione integrata)
- **Azure AD** — ActiveDirectoryDefault

## Installazione

```bash
uv add one-vault
```

## Utilizzo

```python
from one_vault import ConfigFile, build_connection_url

config = ConfigFile()                        # cerca configs.json automaticamente
# oppure
config = ConfigFile("configs.json")           # percorso esplicito

org = config.get_or_raise(3)
url = build_connection_url(org)
# EnvSecretProvider carica .env automaticamente
# mssql+pyodbc://svc_org3:***@sql-prod-01:1433/OrgDB3?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no
```

## Posizioni dei file di configurazione

### Ricerca automatica

Se chiami `ConfigFile()` senza argomenti, cerca in quest'ordine:

| Priorità | Path | Descrizione |
|----------|------|-------------|
| 1 | `configs.json` | Directory di lavoro |
| 2 | `config/configs.json` | Sottodirectory `config` |
| 3 | `config/connections.json` | Nome alternativo in `config` |
| 4 | `/etc/one-vault/configs.json` | Path di sistema (Unix) |
| 5 | `/etc/one-vault/connections.json` | Path di sistema alternativo |

Il primo file trovato viene usato. Se nessuno esiste, viene sollevato `ConfigLoadError` con l'elenco delle posizioni cercate.

### Percorso esplicito

Passa un path qualsiasi:

```python
ConfigFile("data/my-configs.json")
ConfigFile("/etc/app/db-connections.json")
ConfigFile(Path.home() / ".config" / "one-vault" / "configs.json")
```

### File dei segreti (.env / secrets.env)

#### Ricerca automatica

`EnvSecretProvider(auto_load=True)` (default) cerca e carica automaticamente il primo file `.env` trovato in quest'ordine:

| Priorità | Path | Descrizione |
|----------|------|-------------|
| 1 | `.env` | Directory di lavoro |
| 2 | `secrets.env` | Nome alternativo in CWD |
| 3 | `config/.env` | Sottodirectory `config` |
| 4 | `config/secrets.env` | Nome alternativo in `config` |
| 5 | `/etc/one-vault/.env` | Path di sistema (Unix) |
| 6 | `/etc/one-vault/secrets.env` | Path di sistema alternativo |

Il caricamento avviene una sola volta (alla prima istanza di `EnvSecretProvider`). Le variabili già presenti in `os.environ` non vengono sovrascritte.

```python
from one_vault import EnvSecretProvider

provider = EnvSecretProvider()  # carica .env automaticamente
pwd = provider.get_secret("ORG3_DB_PASSWORD")
```

#### Caricamento esplicito

```python
from one_vault import load_env_file

load_env_file()                          # cerca nei path di default
load_env_file("secrets.env")             # file specifico
load_env_file("/etc/app/db-secrets.env") # path assoluto
```

#### Disabilitare l'auto-load

```python
provider = EnvSecretProvider(auto_load=False)
```

#### Consigli di sicurezza

- Tieni i file `.env` e `secrets.env` fuori dal repository git (aggiungili a `.gitignore`)
- Usa permessi restrittivi: `chmod 600 secrets.env`
- In produzione, usa le variabili d'ambiente del sistema (Docker, systemd, CI/CD)

## Formato JSON

```json
[
  {
    "organization_id": 3,
    "config": {
      "host": "sql-prod-01.mycompany.local",
      "port": 1433,
      "database": "OrgDB3",
      "username": "svc_org3",
      "auth_type": "sql",
      "encrypt": true,
      "trust_server_certificate": false,
      "secret_ref": "ORG3_DB_PASSWORD"
    }
  },
  {
    "organization_id": 7,
    "config": {
      "host": "sql-prod-02.mycompany.local",
      "port": 1433,
      "database": "OrgDB7",
      "username": "",
      "auth_type": "windows",
      "encrypt": true,
      "trust_server_certificate": false,
      "secret_ref": null
    }
  }
]
```

## Sviluppo

```bash
uv run pytest
```
