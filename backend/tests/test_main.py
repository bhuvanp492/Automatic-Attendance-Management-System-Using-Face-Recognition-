import pytest
import numpy as np
from app.core.security import encrypt_embedding, decrypt_embedding, get_password_hash, verify_password
from app.services.liveness_engine import liveness_engine

def test_aes_256_embedding_encryption_roundtrip():
    # Generate 512D float32 vector
    original_vector = np.random.randn(512).astype(np.float32)
    original_vector /= np.linalg.norm(original_vector)

    encrypted_str = encrypt_embedding(original_vector)
    assert isinstance(encrypted_str, str)
    assert len(encrypted_str) > 100

    decrypted_vector = decrypt_embedding(encrypted_str, dimension=512)
    assert decrypted_vector.shape == (512,)
    # Verify numpy array numerical equality
    np.testing.assert_almost_equal(original_vector, decrypted_vector, decimal=5)

def test_password_hashing():
    password = "SuperSecretPassword123!"
    hashed = get_password_hash(password)
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_liveness_engine_ear_mar():
    # Test fallback dummy array shape handling
    dummy_landmarks = np.zeros((468, 3))
    ear = liveness_engine.calculate_ear(dummy_landmarks)
    mar = liveness_engine.calculate_mar(dummy_landmarks)
    assert isinstance(ear, float)
    assert isinstance(mar, float)
