"""Téléchargement du dataset AI4I 2020 (UCI, licence CC BY 4.0)."""

import hashlib
import io
import urllib.request
import zipfile

import boto3

from industrial_ai.config import load_storage_settings
from industrial_ai.ingestion.bronze import store_raw_file

SOURCE_URL = (
    "https://archive.ics.uci.edu/static/public/601/"
    "ai4i+2020+predictive+maintenance+dataset.zip"
)


def download(url: str = SOURCE_URL, timeout: int = 60) -> bytes:
    """Télécharge le fichier et retourne son contenu brut."""
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


def compute_sha256(content: bytes) -> str:
    """Retourne l'empreinte SHA-256 en hexadécimal."""
    return hashlib.sha256(content).hexdigest()


def list_archive_files(content: bytes) -> list[str]:
    """Liste les fichiers du zip, sans rien modifier."""
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        return archive.namelist()


def main() -> None:
    settings = load_storage_settings()
    client = boto3.client(
        "s3",
        endpoint_url=settings.endpoint_url,
        aws_access_key_id=settings.access_key,
        aws_secret_access_key=settings.secret_key,
        region_name="us-east-1",
    )
    data = download()
    stored = store_raw_file(
        client, data, compute_sha256(data), "ai4i", "ai4i2020.zip",
        SOURCE_URL, "CC BY 4.0",
    )
    print("Déposé dans Bronze" if stored else "Déjà présent, rien à faire")


if __name__ == "__main__":
    main()