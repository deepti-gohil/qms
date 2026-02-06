import hashlib
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO

from storage.base import StoredObject


class LocalFSStorage:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir).resolve()

    def save(self, fileobj: BinaryIO, file_name: str, mime_type: str) -> StoredObject:
        now = datetime.now(timezone.utc)
        safe_name = self._safe_filename(file_name)
        storage_key = (
            f"{now.year:04d}/{now.month:02d}/{now.day:02d}/{uuid.uuid4()}_{safe_name}"
        )
        dest_path = (self.root_dir / storage_key).resolve()
        if self.root_dir not in dest_path.parents:
            raise RuntimeError("Invalid storage path.")
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        digest = hashlib.sha256()
        size_bytes = 0
        with dest_path.open("wb") as handle:
            while True:
                chunk = fileobj.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
                digest.update(chunk)
                size_bytes += len(chunk)

        return StoredObject(
            storage_key=storage_key,
            size_bytes=size_bytes,
            checksum_sha256=digest.hexdigest(),
            mime_type=mime_type,
            file_name=file_name,
        )

    def open(self, storage_key: str) -> BinaryIO:
        path = (self.root_dir / storage_key).resolve()
        if self.root_dir not in path.parents or not path.is_file():
            raise FileNotFoundError("File not found.")
        return path.open("rb")

    def delete(self, storage_key: str) -> None:
        path = (self.root_dir / storage_key).resolve()
        if self.root_dir not in path.parents or not path.is_file():
            raise FileNotFoundError("File not found.")
        os.remove(path)

    def _safe_filename(self, file_name: str) -> str:
        base = Path(file_name).name
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", base).strip("._")
        return safe or "file"
