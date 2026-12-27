"""Transformation des données AI4I de Bronze vers Silver."""

import io

import boto3
import pandas as pd

from industrial_ai.config import load_storage_settings

# Ancien nom : nouveau nom
COLUMNS = {
    "UDI": "udi",
    "Product ID": "product_id",
    "Type": "product_type",
    "Air temperature [K]": "air_temperature_k",
    "Process temperature [K]": "process_temperature_k",
    "Rotational speed [rpm]": "rotational_speed_rpm",
    "Torque [Nm]": "torque_nm",
    "Tool wear [min]": "tool_wear_min",
    "Machine failure": "machine_failure",
    "TWF": "twf",
    "HDF": "hdf",
    "PWF": "pwf",
    "OSF": "osf",
    "RNF": "rnf",
}


def to_silver(raw: pd.DataFrame) -> pd.DataFrame:
    """Renomme les colonnes et marque les incohérences, sans rien supprimer."""
    df = raw.rename(columns=COLUMNS)

    failure = df["machine_failure"] == 1
    any_cause = df[["twf", "hdf", "pwf", "osf", "rnf"]].any(axis=1)

    df["unknown_cause"] = failure & ~any_cause
    df["rnf_without_failure"] = ~failure & (df["rnf"] == 1)
    return df

def main() -> None:
    s = load_storage_settings()
    client = boto3.client(
        "s3",
        endpoint_url=s.endpoint_url,
        aws_access_key_id=s.access_key,
        aws_secret_access_key=s.secret_key,
        region_name="us-east-1",
    )

    # Créer le bucket silver s'il n'existe pas
    buckets = [b["Name"] for b in client.list_buckets()["Buckets"]]
    if "silver" not in buckets:
        client.create_bucket(Bucket="silver")

    for item in client.list_objects_v2(Bucket="bronze", Prefix="ai4i/")["Contents"]:
        key = item["Key"]
        if not key.endswith(".zip"):
            continue

        # Lire, transformer
        body = client.get_object(Bucket="bronze", Key=key)["Body"].read()
        silver = to_silver(pd.read_csv(io.BytesIO(body), compression="zip"))

        # Écrire en Parquet
        buffer = io.BytesIO()
        silver.to_parquet(buffer, index=False)
        target = key.replace("ai4i2020.zip", "measurements.parquet")
        client.put_object(Bucket="silver", Key=target, Body=buffer.getvalue())
        print(f"{len(silver)} lignes écrites dans silver/{target}")


if __name__ == "__main__":
    main()