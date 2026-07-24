import base64
import os
import json
from datetime import datetime, timedelta
from typing import Optional, Union, Any, List
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from passlib.context import CryptContext
from jose import jwt, JWTError
from app.core.config import settings

# Password Hashing Context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError:
        return None

# AES-256 GCM Embedding Encryption
def _get_aes_key() -> bytes:
    # Ensure 32 bytes key for AES-256
    raw_key = settings.AES_256_KEY.encode('utf-8')
    if len(raw_key) < 32:
        raw_key = raw_key.ljust(32, b'0')
    return raw_key[:32]

def encrypt_embedding(embedding: np.ndarray) -> str:
    """
    Encrypts a 512D float32 numpy vector into an AES-256 GCM base64 string.
    """
    key = _get_aes_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    
    # Serialize float list to JSON or binary float32 bytes
    data_bytes = embedding.astype(np.float32).tobytes()
    ciphertext = aesgcm.encrypt(nonce, data_bytes, None)
    
    # Pack nonce + ciphertext and return base64
    combined = nonce + ciphertext
    return base64.b64encode(combined).decode('utf-8')

def decrypt_embedding(encrypted_str: str, dimension: int = 512) -> np.ndarray:
    """
    Decrypts an AES-256 GCM base64 string back into a 512D float32 numpy vector.
    """
    key = _get_aes_key()
    aesgcm = AESGCM(key)
    combined = base64.b64decode(encrypted_str.encode('utf-8'))
    
    nonce = combined[:12]
    ciphertext = combined[12:]
    
    data_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    array = np.frombuffer(data_bytes, dtype=np.float32)
    return array.reshape((dimension,))
