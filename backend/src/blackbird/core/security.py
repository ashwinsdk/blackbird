"""Encryption helpers for BlackBird. Personal, educational, and legitimate research use only."""

import json
from typing import Any

from cryptography.fernet import Fernet

from .config import Settings


class EncryptionManager:
    def __init__(self, settings: Settings) -> None:
        self.enabled = settings.encryption_enabled
        self._fernet: Fernet | None = None
        if self.enabled and settings.encryption_key:
            self._fernet = Fernet(settings.encryption_key.encode("utf-8"))

    def encrypt_dict(self, payload: dict[str, Any]) -> bytes:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        if self._fernet:
            return self._fernet.encrypt(data)
        return data

    def decrypt_dict(self, blob: bytes | None) -> dict[str, Any] | None:
        if blob is None:
            return None
        raw = self._fernet.decrypt(blob) if self._fernet else blob
        return json.loads(raw.decode("utf-8"))
