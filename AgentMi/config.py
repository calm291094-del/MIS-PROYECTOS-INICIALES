# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# RUTAS BASE
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# SEGURIDAD
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# BASE DE DATOS
DB_PATH = Path(os.getenv("DB_PATH", BASE_DIR / "login" / "db.sqlite3"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# CONFIGURACIÓN DE MODELOS
LLM_MODEL_PATH = os.getenv("LLM_MODEL_PATH", "models/llm/qwen2.5-1.5b-instruct-q4_k_m.gguf")
EMBEDDINGS_PATH = os.getenv("EMBEDDINGS_PATH", "models/embeddings")

# USUARIO ADMIN
ADMIN_USER = os.getenv("ADMIN_USER", "root")
ADMIN_PASS = os.getenv("ADMIN_PASS", "4815162342")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "root@agentmi.local")

# ENTORNO
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# CORS (Simplificado para FastAPI)
BACKEND_CORS_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000",
]