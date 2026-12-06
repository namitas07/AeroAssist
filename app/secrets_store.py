"""Where secrets come from: environment variables first, then Google Secret Manager.

Local dev   : put values in ~/aeroassist/.env (never committed) - loaded below.
Cloud       : set AEROASSIST_SECRET_MANAGER=1 and the secrets are read from Secret Manager
              (project = app.config.PROJECT, secret name = the variable name, latest version).
"""
import os
from functools import lru_cache
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:          # python-dotenv missing: plain environment variables still work
    pass


@lru_cache(maxsize=None)
def _from_secret_manager(name: str):
    from google.cloud import secretmanager
    from app.config import PROJECT
    client = secretmanager.SecretManagerServiceClient()
    ref = f"projects/{PROJECT}/secrets/{name}/versions/latest"
    return client.access_secret_version(request={"name": ref}).payload.data.decode("utf-8")


def get_secret(name: str, default=None):
    value = os.environ.get(name)
    if value:
        return value
    if os.environ.get("AEROASSIST_SECRET_MANAGER") == "1":
        try:
            return _from_secret_manager(name)
        except Exception:    # missing secret / no permission: treated as "not set"
            return default
    return default
