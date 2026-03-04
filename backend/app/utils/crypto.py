import base64
import hashlib
from cryptography.fernet import Fernet, InvalidToken
from app.config import settings

_fernet: Fernet | None = None


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        key = settings.encryption_key.encode()
        try:
            _fernet = Fernet(key)
        except Exception:
            # Derive a valid Fernet key for local/dev setups with placeholder values.
            derived = base64.urlsafe_b64encode(hashlib.sha256(key).digest())
            _fernet = Fernet(derived)
    return _fernet


def encrypt_key(plaintext: str) -> str:
    return _get_fernet().encrypt(plaintext.encode()).decode()


def decrypt_key(ciphertext: str) -> str:
    return _get_fernet().decrypt(ciphertext.encode()).decode()


def mask_key(key: str | None) -> str | None:
    if not key:
        return None
    try:
        decrypted = decrypt_key(key)
    except InvalidToken:
        decrypted = key
    if len(decrypted) <= 8:
        return "****"
    return decrypted[:4] + "****" + decrypted[-4:]
