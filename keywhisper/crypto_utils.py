import base64
import os
import sys
import getpass
from dataclasses import dataclass
from typing import Tuple

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

PBKDF2_ITERATIONS = 200_000
SALT_SIZE = 16  # 128-bit salt
HEADER = b"KW1"  # version/header identifier

class CryptoError(Exception):
    """Custom exception for crypto operations."""

@dataclass
class EncryptResult:
    salt: bytes
    token: bytes  # Fernet token (already includes its own IV, timestamp, HMAC)

    def to_compact(self) -> str:
        return f"{HEADER.decode()}:" \
               f"{base64.urlsafe_b64encode(self.salt).decode()}:" \
               f"{self.token.decode()}"


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 32-byte key for Fernet from password and salt."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
        backend=default_backend(),
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))


def encrypt_text(plaintext: str, password: str) -> str:
    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    f = Fernet(key)
    token = f.encrypt(plaintext.encode())
    result = EncryptResult(salt=salt, token=token)
    return result.to_compact()


def decrypt_text(compact: str, password: str) -> str:
    try:
        parts = compact.split(":")
        if len(parts) != 3 or parts[0].encode() != HEADER:
            raise CryptoError("密文格式不正确或版本不匹配")
        _, salt_b64, token_b64 = parts
        salt = base64.urlsafe_b64decode(salt_b64.encode())
        token = token_b64.encode()
        key = derive_key(password, salt)
        f = Fernet(key)
        plaintext = f.decrypt(token)
        return plaintext.decode()
    except (InvalidToken, ValueError, base64.binascii.Error) as e:
        raise CryptoError("解密失败，口令可能不正确或数据损坏") from e


def encrypt_file(input_path: str, output_path: str, password: str):
    with open(input_path, 'rb') as f:
        data = f.read()
    compact = encrypt_text(data.decode('utf-8', errors='replace'), password)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(compact)


def decrypt_file(input_path: str, output_path: str, password: str):
    with open(input_path, 'r', encoding='utf-8') as f:
        compact = f.read()
    plaintext = decrypt_text(compact, password)
    with open(output_path, 'wb') as f:
        f.write(plaintext.encode('utf-8'))


def prompt_password(confirm: bool = False) -> str:
    pwd = getpass.getpass('输入口令: ')
    if confirm:
        pwd2 = getpass.getpass('再次确认口令: ')
        if pwd != pwd2:
            print('两次输入不一致', file=sys.stderr)
            sys.exit(1)
    if not pwd:
        print('口令不能为空', file=sys.stderr)
        sys.exit(1)
    return pwd
