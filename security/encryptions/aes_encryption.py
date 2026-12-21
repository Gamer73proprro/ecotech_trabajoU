import base64
import binascii
import hashlib
import os

from Crypto.Cipher import AES

try:
    from .encryption import Encryption
except ImportError:
    from encryption import Encryption


class AESEncryption(Encryption):
    def __init__(self, key: str | bytes | None = None) -> None:
        key = key if key is not None else os.getenv("AES_ENCRYPTION_KEY")
        if key is None:
            raise ValueError(
                "Se requiere una clave mediante key o la variable AES_ENCRYPTION_KEY"
            )

        if isinstance(key, str):
            raw_key = key.encode("utf-8")
        else:
            raw_key = key

        if len(raw_key) not in (16, 24, 32):
            raw_key = hashlib.sha256(raw_key).digest()

        self._key = raw_key

    def encrypt(self, data: str) -> str:
        if not isinstance(data, str):
            raise TypeError("data debe ser una cadena")

        nonce = os.urandom(12)
        cipher = AES.new(self._key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(data.encode("utf-8"))
        return base64.b64encode(nonce + tag + ciphertext).decode("ascii")

    def decrypt(self, encrypted_data: str) -> str:
        if not isinstance(encrypted_data, str):
            raise TypeError("encrypted_data debe ser una cadena")

        try:
            payload = base64.b64decode(encrypted_data, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ValueError("Los datos cifrados no tienen formato Base64 valido") from exc

        if len(payload) < 28:
            raise ValueError("Los datos cifrados estan incompletos")

        nonce = payload[:12]
        tag = payload[12:28]
        ciphertext = payload[28:]
        cipher = AES.new(self._key, AES.MODE_GCM, nonce=nonce)

        try:
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        except ValueError as exc:
            raise ValueError("Los datos cifrados son invalidos o la clave es incorrecta") from exc

        return plaintext.decode("utf-8")