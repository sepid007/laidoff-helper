from __future__ import annotations

import hashlib
import hmac
import secrets


def derive_key(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=64,
        maxmem=64 * 1024 * 1024,
    )


def verifier(key: bytes) -> bytes:
    return hmac.new(key[32:], b"journal-lock", hashlib.sha256).digest()


def _stream(key: bytes, nonce: bytes, length: int) -> bytes:
    chunks = []
    counter = 0
    produced = 0
    while produced < length:
        block = hmac.new(key[:32], nonce + counter.to_bytes(8, "big"), hashlib.sha256).digest()
        chunks.append(block)
        produced += len(block)
        counter += 1
    return b"".join(chunks)[:length]


def encrypt(key: bytes, entry_date: str, body: str) -> tuple[str, str, str]:
    nonce = secrets.token_bytes(16)
    plain = body.encode("utf-8")
    cipher = bytes(left ^ right for left, right in zip(plain, _stream(key, nonce, len(plain))))
    tag = hmac.new(key[32:], entry_date.encode("utf-8") + nonce + cipher, hashlib.sha256).digest()
    return cipher.hex(), nonce.hex(), tag.hex()


def decrypt(key: bytes, entry_date: str, ciphertext: str, nonce: str, tag: str) -> str:
    cipher = bytes.fromhex(ciphertext)
    nonce_bytes = bytes.fromhex(nonce)
    expected = hmac.new(key[32:], entry_date.encode("utf-8") + nonce_bytes + cipher, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, bytes.fromhex(tag)):
        raise ValueError("Journal could not be read")
    plain = bytes(left ^ right for left, right in zip(cipher, _stream(key, nonce_bytes, len(cipher))))
    return plain.decode("utf-8")


def new_salt() -> bytes:
    return secrets.token_bytes(16)
