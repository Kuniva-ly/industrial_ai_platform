"""Tests d'intégration : nécessitent les services Docker démarrés."""

import os
import uuid

import boto3
import psycopg
from dotenv import load_dotenv

load_dotenv()


def test_postgres_accepts_password_connection() -> None:
    with psycopg.connect(
        host="localhost",
        port=5432,
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        connect_timeout=5,
    ) as connection:
        assert connection.execute("SELECT 1").fetchone() == (1,)


def test_object_storage_write_then_read() -> None:
    client = boto3.client(
        "s3",
        endpoint_url="http://localhost:8333",
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name="us-east-1",
    )
    # Bucket temporaire : on ne pollue jamais Bronze avec des tests.
    bucket = f"test-{uuid.uuid4().hex}"
    client.create_bucket(Bucket=bucket)
    try:
        client.put_object(Bucket=bucket, Key="probe.txt", Body=b"hello")
        response = client.get_object(Bucket=bucket, Key="probe.txt")
        assert response["Body"].read() == b"hello"
    finally:
        client.delete_object(Bucket=bucket, Key="probe.txt")
        client.delete_bucket(Bucket=bucket)