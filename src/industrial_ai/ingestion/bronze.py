"""Dépôt de fichiers bruts dans la couche Bronze."""

import json
from datetime import UTC, datetime

from botocore.exceptions import ClientError


def object_exists(client, bucket: str, key: str) -> bool:
    """Indique si un objet existe déjà."""
    try:
        client.head_object(Bucket=bucket, Key=key)
        return True
    except ClientError as error:
        if error.response["Error"]["Code"] == "404":
            return False
        raise


def store_raw_file(
    client, content: bytes, sha256: str, dataset: str, filename: str,
    source_url: str, license_name: str, bucket: str = "bronze",
) -> bool:
    """Dépose le fichier et son manifeste. Retourne False s'il est déjà présent."""
    prefix = f"{dataset}/{sha256}"
    manifest_key = f"{prefix}/manifest.json"
    if object_exists(client, bucket, manifest_key):
        return False

    manifest = {
        "dataset": dataset,
        "filename": filename,
        "source_url": source_url,
        "license": license_name,
        "size_bytes": len(content),
        "sha256": sha256,
        "ingested_at": datetime.now(UTC).isoformat(),
    }
    client.put_object(Bucket=bucket, Key=f"{prefix}/{filename}", Body=content)
    # Le manifeste est écrit en dernier : il confirme que le dépôt est complet.
    client.put_object(Bucket=bucket, Key=manifest_key, Body=json.dumps(manifest, indent=2))
    return True