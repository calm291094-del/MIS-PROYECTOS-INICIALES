# core/auth.py
import sqlite3
import hashlib
import secrets
import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from fastapi import HTTPException, Depends, status, Cookie
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# Importar 'config' directamente
# Como auth.py está en la carpeta 'core', necesitamos asegurarnos que la raíz esté en el path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, DB_PATH, ADMIN_USER, ADMIN_PASS, ADMIN_EMAIL

security = HTTPBearer()

class UserDatabase:
    """Gestor de base de datos SQLite para usuarios"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    email TEXT,
                    role TEXT DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            self._ensure_root_user(cursor)
            conn.commit()
    
    def _ensure_root_user(self, cursor):
        cursor.execute("SELECT id FROM users WHERE username = ?", (ADMIN_USER,))
        if not cursor.fetchone():
            password_hash = hashlib.sha256(ADMIN_PASS.encode()).hexdigest()
            cursor.execute(
                "INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
                (ADMIN_USER, password_hash, ADMIN_EMAIL, 'admin')
            )
            print(f"✅ Usuario {ADMIN_USER} creado exitosamente")
    
    def create_user(self, username: str, password: str, email: str = None) -> Tuple[bool, str]:
        try:
            if len(username) < 3: return False, "Usuario muy corto"
            if len(password) < 4: return False, "Contraseña muy corta"
            
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
                if cursor.fetchone(): return False, "El usuario ya existe"
                
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                cursor.execute("INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                             (username, password_hash, email))
                conn.commit()
                return True, "Usuario creado"
        except Exception as e:
            return False, str(e)
    
    def authenticate(self, username: str, password: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        try:
            with self._get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
                user = cursor.fetchone()
                
                if not user: return False, None, "Usuario no encontrado"
                
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                if password_hash != user['password_hash']: return False, None, "Contraseña incorrecta"
                
                # Generar Token JWT
                token_data = {
                    "sub": user['username'],
                    "id": user['id'],
                    "role": user['role'],
                    "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
                }
                token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
                
                user_data = {
                    "id": user['id'], "username": user['username'], 
                    "email": user['email'], "role": user['role']
                }
                return True, user_data, token
        except Exception as e:
            print(f"Error auth: {e}")
            return False, None, str(e)

_db_instance = None

def get_db():
    global _db_instance
    if _db_instance is None: _db_instance = UserDatabase()
    return _db_instance

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise HTTPException(status_code=401, detail="Token inválido")
        return payload
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="No se pudo validar las credenciales")