# bases/agent_charlie/config.py
"""
Configuración del Agente Charlie
"""

import sys
from pathlib import Path

# Palabra para activar (solo para modo voz, no usado en modo texto)
WAKE_WORD = "charlie"

# Tecla para activar por botón
HOTKEY = "f12"

# Modo de escucha - 'text' para solo texto, 'hotkey' para voz, 'always' para siempre
LISTENING_MODE = "text"  # Usar 'text' para modo sin micrófono

# Dispositivo de micrófono (None = por defecto)
MIC_DEVICE_INDEX = None

# Sensibilidad del micrófono
ENERGY_THRESHOLD = 300