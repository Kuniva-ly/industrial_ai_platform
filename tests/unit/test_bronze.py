"""Tests unitaires du dépôt dans la couche Bronze."""

import json

from botocore.exceptions import ClientError

from industrial_ai.ingestion.bronze import store_raw_file


class FakeS3:
    """Imite les deux méthodes S3 utilisées, avec un dictionnaire."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes | str] = {}

    def head_object(self, Bucket: str, Key: str) -> None:
        if Key not in self.objects:
            raise ClientError({"Error": {"Code": "404"}}, "HeadObject")

    def put_object(self, Bucket: str, Key: str, Body: bytes | str) -> None:
        self.objects[Key] = Body


def store(client: FakeS3) -> bool:
    return store_raw_file(
        client, b"abc", "123", "ai4i", "file.zip", "https://example.org", "CC BY 4.0"
    )


def test_first_store_writes_file_and_manifest() -> None:
    client = FakeS3()

    assert store(client) is True
    assert client.objects["ai4i/123/file.zip"] == b"abc"
    manifest = json.loads(client.objects["ai4i/123/manifest.json"])
    assert manifest["size_bytes"] == 3
    assert manifest["sha256"] == "123"


def test_second_store_changes_nothing() -> None:
    client = FakeS3()
    store(client)
    before = dict(client.objects)

    assert store(client) is False
    assert client.objects == before