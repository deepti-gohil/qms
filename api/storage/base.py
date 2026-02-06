from dataclasses import dataclass
from typing import BinaryIO, Protocol


@dataclass
class StoredObject:
    storage_key: str
    size_bytes: int
    checksum_sha256: str
    mime_type: str
    file_name: str


class StorageBackend(Protocol):
    def save(self, fileobj: BinaryIO, file_name: str, mime_type: str) -> StoredObject:
        ...

    def open(self, storage_key: str) -> BinaryIO:
        ...

    def delete(self, storage_key: str) -> None:
        ...
