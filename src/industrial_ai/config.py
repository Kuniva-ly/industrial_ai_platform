"""Configuration du projet, lue depuis l'environnement."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class StorageSettings:
    """Paramètres de connexion au stockage S3."""

    endpoint_url: str
    access_key: str
    secret_key: str = field(repr=False)  # jamais affichée dans les logs


def load_storage_settings() -> StorageSettings:
    """Lit les variables, et échoue tout de suite s'il en manque une."""
    load_dotenv()
    return StorageSettings(
        endpoint_url=os.getenv("S3_ENDPOINT_URL", "http://localhost:8333"),
        access_key=os.environ["S3_ACCESS_KEY"],
        secret_key=os.environ["S3_SECRET_KEY"],
    )