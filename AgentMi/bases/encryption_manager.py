# bases/encryption_manager.py - Versión corregida
"""
Sistema de encriptación - Versión compatible
"""

import os
import json
import base64
import hashlib
import secrets
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Intentar importar cryptography
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
    print("✅ Cryptography disponible")
except ImportError:
    CRYPTO_AVAILABLE = False
    print("⚠️ Cryptography no disponible - Usando encriptación simple")


class SimpleEncryption:
    """Encriptación simple usando hashlib (fallback cuando cryptography no está)"""
    
    def __init__(self, key: bytes):
        self.key = key
    
    def encrypt(self, data: bytes) -> bytes:
        """Encriptación simple (XOR con hash)"""
        result = bytearray()
        for i, byte in enumerate(data):
            result.append(byte ^ self.key[i % len(self.key)])
        return bytes(result)
    
    def decrypt(self, data: bytes) -> bytes:
        """Desencriptación simple"""
        return self.encrypt(data)  # XOR es simétrico


class EncryptionManager:
    """Gestor de encriptación - Versión compatible"""
    
    def __init__(self):
        self.key_dir = Path("./data/keys")
        self.key_dir.mkdir(parents=True, exist_ok=True)
        
        self.master_key_file = self.key_dir / "master.key"
        self._master_key = None
        self._load_or_create_master_key()
    
    def _load_or_create_master_key(self):
        """Carga o crea la clave maestra"""
        if self.master_key_file.exists():
            with open(self.master_key_file, 'rb') as f:
                self._master_key = f.read()
        else:
            # Generar nueva clave
            self._master_key = os.urandom(32)
            with open(self.master_key_file, 'wb') as f:
                f.write(self._master_key)
            os.chmod(self.master_key_file, 0o600)
    
    def _derive_key(self, salt: bytes) -> bytes:
        """Deriva clave usando PBKDF2 (implementación manual si es necesario)"""
        if CRYPTO_AVAILABLE:
            try:
                from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
                from cryptography.hazmat.primitives import hashes
                
                kdf = PBKDF2(
                    algorithm=hashes.SHA256(),
                    length=32,
                    salt=salt,
                    iterations=100000,
                )
                return kdf.derive(self._master_key)
            except Exception as e:
                print(f"⚠️ Error en PBKDF2: {e}")
        
        # Fallback: implementación manual de PBKDF2
        return self._pbkdf2_manual(self._master_key, salt, 100000, 32)
    
    def _pbkdf2_manual(self, password: bytes, salt: bytes, iterations: int, dklen: int) -> bytes:
        """Implementación manual de PBKDF2-HMAC-SHA256"""
        def hmac_sha256(key: bytes, data: bytes) -> bytes:
            import hmac
            return hmac.new(key, data, hashlib.sha256).digest()
        
        def pbkdf2_function(password: bytes, salt: bytes, iterations: int, dklen: int) -> bytes:
            from math import ceil
            from hashlib import sha256
            
            blocks = ceil(dklen / 32)
            result = bytearray()
            
            for i in range(1, blocks + 1):
                u = hmac_sha256(password, salt + i.to_bytes(4, 'big'))
                ui = u
                for _ in range(iterations - 1):
                    u = hmac_sha256(password, u)
                    ui = bytes(a ^ b for a, b in zip(ui, u))
                result.extend(ui)
            
            return bytes(result[:dklen])
        
        return pbkdf2_function(password, salt, iterations, dklen)
    
    def encrypt_data(self, data: str, context: str = "default") -> str:
        """Encripta datos"""
        salt = os.urandom(32)
        key = self._derive_key(salt)
        nonce = os.urandom(12)
        
        if CRYPTO_AVAILABLE:
            try:
                from cryptography.hazmat.primitives.ciphers.aead import AESGCM
                aesgcm = AESGCM(key)
                ciphertext = aesgcm.encrypt(nonce, data.encode('utf-8'), context.encode('utf-8'))
                encrypted = salt + nonce + ciphertext
                return base64.b64encode(encrypted).decode('utf-8')
            except:
                pass
        
        # Fallback a encriptación simple
        cipher = SimpleEncryption(key)
        encrypted = salt + nonce + cipher.encrypt(data.encode('utf-8'))
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt_data(self, encrypted_data: str, context: str = "default") -> str:
        """Desencripta datos"""
        try:
            data = base64.b64decode(encrypted_data)
            salt = data[:32]
            nonce = data[32:44]
            ciphertext = data[44:]
            
            key = self._derive_key(salt)
            
            if CRYPTO_AVAILABLE:
                try:
                    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
                    aesgcm = AESGCM(key)
                    plaintext = aesgcm.decrypt(nonce, ciphertext, context.encode('utf-8'))
                    return plaintext.decode('utf-8')
                except:
                    pass
            
            # Fallback
            cipher = SimpleEncryption(key)
            return cipher.decrypt(ciphertext).decode('utf-8')
        except Exception as e:
            return encrypted_data