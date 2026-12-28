"""Transformation des données AI4I de Silver vers Gold."""

import io
import math

import boto3
import pandas as pd

from industrial_ai.config import load_storage_settings

KEPT_COLUMNS = [
    "udi",
    "product_type",
    "air_temperature_k",
    "process_temperature_k",
    "rotational_speed_rpm",
    "torque_nm",
    "tool_wear_min",
    "machine_failure",
]


def to_gold(silver: pd.DataFrame) -> pd.DataFrame:
    """Sélectionne les colonnes utiles et ajoute deux variables physiques."""
    df = silver[KEPT_COLUMNS].copy()

    df["temperature_delta_k"] = df["process_temperature_k"] - df["air_temperature_k"]

    # Puissance (W) = couple (Nm) x vitesse (rad/s)
    df["power_w"] = df["torque_nm"] * df["rotational_speed_rpm"] * 2 * math.pi / 60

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

    buckets = [b["Name"] for b in client.list_buckets()["Buckets"]]
    if "gold" not in buckets:
        client.create_bucket(Bucket="gold")

    for item in client.list_objects_v2(Bucket="silver", Prefix="ai4i/")["Contents"]:
        key = item["Key"]
        if not key.endswith("measurements.parquet"):
            continue

        body = client.get_object(Bucket="silver", Key=key)["Body"].read()
        gold = to_gold(pd.read_parquet(io.BytesIO(body)))

        buffer = io.BytesIO()
        gold.to_parquet(buffer, index=False)
        target = key.replace("measurements.parquet", "features.parquet")
        client.put_object(Bucket="gold", Key=target, Body=buffer.getvalue())
        print(f"{len(gold)} lignes écrites dans gold/{target}")


if __name__ == "__main__":
    main()