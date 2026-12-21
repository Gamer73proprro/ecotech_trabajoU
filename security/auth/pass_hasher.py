import base64
import binascii
import hashlib
import hmac
import secrets

from utils.input_validator import InputValidator


class PassHasher:
    ALGORITHM = "pbkdf2_sha256"
    ITERATIONS = 600_000
    SALT_LENGTH = 16
    HASH_LENGTH = 32

    @classmethod
    def hash_password(cls, password: str) -> str:
        if not isinstance(password, str) or not InputValidator.validate_password(password):
            raise ValueError(
                "La contraseña debe tener al menos ocho caracteres, letras y números."
            )

        salt = secrets.token_bytes(cls.SALT_LENGTH)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            cls.ITERATIONS,
            dklen=cls.HASH_LENGTH,
        )
        return "$".join(
            (
                cls.ALGORITHM,
                str(cls.ITERATIONS),
                base64.b64encode(salt).decode("ascii"),
                base64.b64encode(digest).decode("ascii"),
            )
        )

    @classmethod
    def verify_password(cls, password: str, encoded_hash: str) -> bool:
        if not isinstance(password, str) or not isinstance(encoded_hash, str):
            return False

        try:
            algorithm, iterations_text, salt_text, digest_text = encoded_hash.split("$")
            iterations = int(iterations_text)
            if (
                algorithm != cls.ALGORITHM
                or not cls.ITERATIONS <= iterations <= 1_000_000
            ):
                return False

            salt = base64.b64decode(salt_text, validate=True)
            expected_digest = base64.b64decode(digest_text, validate=True)
            if len(salt) != cls.SALT_LENGTH or len(expected_digest) != cls.HASH_LENGTH:
                return False

            actual_digest = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                iterations,
                dklen=cls.HASH_LENGTH,
            )
            return hmac.compare_digest(actual_digest, expected_digest)
        except (ValueError, TypeError, binascii.Error):
            return False