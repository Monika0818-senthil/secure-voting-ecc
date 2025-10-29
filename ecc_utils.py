# ecc_utils.py
# Uses the `ecdsa` library to generate keys, sign, and verify.
from ecdsa import SigningKey, VerifyingKey, SECP256k1, BadSignatureError
import base64

def generate_keypair():
    sk = SigningKey.generate(curve=SECP256k1)
    vk = sk.get_verifying_key()
    return sk, vk

def serialize_private_key(sk: SigningKey) -> str:
    # PEM-like text for simplicity
    return sk.to_pem().decode('utf-8')

def serialize_public_key(vk: VerifyingKey) -> str:
    return vk.to_pem().decode('utf-8')

def deserialize_private_key(pem: str) -> SigningKey:
    return SigningKey.from_pem(pem.encode('utf-8'))

def deserialize_public_key(pem: str) -> VerifyingKey:
    return VerifyingKey.from_pem(pem.encode('utf-8'))

def sign_message(sk: SigningKey, message: bytes) -> str:
    sig = sk.sign(message)
    return base64.b64encode(sig).decode('utf-8')

def verify_signature(vk: VerifyingKey, message: bytes, signature_b64: str) -> bool:
    try:
        sig = base64.b64decode(signature_b64)
        return vk.verify(sig, message)
    except (BadSignatureError, Exception):
        return False
