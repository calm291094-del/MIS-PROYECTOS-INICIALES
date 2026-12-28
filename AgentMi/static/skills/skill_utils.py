# skills/skill_utils.py
# Utilidades compartidas por varias skills

import os
import json
from pathlib import Path
from datetime import datetime

DATA_FOLDER = Path("./data")
DATA_FOLDER.mkdir(exist_ok=True)

def guardar_json(nombre: str, datos: dict):
    """Guarda datos en un archivo JSON dentro de data/"""
    ruta = DATA_FOLDER / f"{nombre}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

def cargar_json(nombre: str, default=None):
    """Carga datos desde un JSON, si no existe retorna default ({} si no se indica)"""
    ruta = DATA_FOLDER / f"{nombre}.json"
    if not ruta.exists():
        return default if default is not None else {}
    with open(ruta, "r", encoding="utf-8") as f:
        return json.load(f)

def formatear_moneda(cup: float) -> str:
    """Convierte número a moneda cubana (CUP) con formato"""
    return f"{cup:,.2f} CUP".replace(",", ".")

def fecha_actual():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")