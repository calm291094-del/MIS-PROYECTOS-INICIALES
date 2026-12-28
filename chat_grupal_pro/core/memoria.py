# core/memoria.py
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class MemoriaChat:
    def __init__(self, db_path="datos/chat_memoria.db"):
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self._inicializar_db()
    
    def _inicializar_db(self):
        """Crear tablas si no existen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de mensajes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                personaje TEXT,
                contenido TEXT,
                tipo TEXT,
                sesion_id TEXT
            )
        ''')
        
        # Tabla de contexto por personaje
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contexto_personaje (
                personaje TEXT PRIMARY KEY,
                resumen_contexto TEXT,
                ultima_actualizacion TEXT
            )
        ''')
        
        # Tabla de estadísticas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS estadisticas (
                fecha TEXT PRIMARY KEY,
                total_mensajes INTEGER,
                personajes_usados TEXT,
                tiempo_sesion INTEGER
            )
        ''')
        
        # Tabla de preferencias
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS preferencias (
                clave TEXT PRIMARY KEY,
                valor TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def guardar_mensaje(self, personaje: str, contenido: str, tipo: str, sesion_id: str = "default"):
        """Guardar un mensaje en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute(
            "INSERT INTO mensajes (timestamp, personaje, contenido, tipo, sesion_id) VALUES (?, ?, ?, ?, ?)",
            (timestamp, personaje, contenido, tipo, sesion_id)
        )
        
        conn.commit()
        conn.close()
    
    def obtener_historial(self, 
                         personaje: Optional[str] = None, 
                         limite: int = 100,
                         sesion_id: str = "default") -> List[Dict]:
        """Obtener historial de mensajes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if personaje:
            cursor.execute(
                "SELECT timestamp, personaje, contenido, tipo FROM mensajes WHERE personaje = ? AND sesion_id = ? ORDER BY timestamp DESC LIMIT ?",
                (personaje, sesion_id, limite)
            )
        else:
            cursor.execute(
                "SELECT timestamp, personaje, contenido, tipo FROM mensajes WHERE sesion_id = ? ORDER BY timestamp DESC LIMIT ?",
                (sesion_id, limite)
            )
        
        resultados = cursor.fetchall()
        conn.close()
        
        return [
            {"timestamp": r[0], "personaje": r[1], "contenido": r[2], "tipo": r[3]}
            for r in resultados
        ][::-1]
    
    def guardar_contexto_personaje(self, personaje: str, resumen: str):
        """Guardar contexto/resumen de conversación por personaje"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute(
            "INSERT OR REPLACE INTO contexto_personaje (personaje, resumen_contexto, ultima_actualizacion) VALUES (?, ?, ?)",
            (personaje, resumen, timestamp)
        )
        
        conn.commit()
        conn.close()
    
    def obtener_contexto_personaje(self, personaje: str) -> Optional[str]:
        """Obtener contexto guardado de un personaje"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT resumen_contexto FROM contexto_personaje WHERE personaje = ?",
            (personaje,)
        )
        
        resultado = cursor.fetchone()
        conn.close()
        
        return resultado[0] if resultado else None
    
    def obtener_estadisticas(self) -> Dict:
        """Obtener estadísticas de uso"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total mensajes
        cursor.execute("SELECT COUNT(*) FROM mensajes")
        total_mensajes = cursor.fetchone()[0]
        
        # Mensajes por personaje
        cursor.execute("""
            SELECT personaje, COUNT(*) as cantidad 
            FROM mensajes 
            GROUP BY personaje 
            ORDER BY cantidad DESC
        """)
        por_personaje = {r[0]: r[1] for r in cursor.fetchall()}
        
        # Última actividad
        cursor.execute("SELECT MAX(timestamp) FROM mensajes")
        ultima_actividad = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_mensajes": total_mensajes,
            "por_personaje": por_personaje,
            "ultima_actividad": ultima_actividad
        }
    
    def limpiar_historial(self, sesion_id: str = "default"):
        """Limpiar historial de una sesión"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM mensajes WHERE sesion_id = ?", (sesion_id,))
        
        conn.commit()
        conn.close()
    
    def exportar_historial_json(self, archivo: str = "datos/exportaciones/historial.json"):
        """Exportar historial a JSON"""
        os.makedirs(os.path.dirname(archivo), exist_ok=True)
        
        historial = self.obtener_historial(limite=1000)
        estadisticas = self.obtener_estadisticas()
        
        datos_exportacion = {
            "fecha_exportacion": datetime.now().isoformat(),
            "estadisticas": estadisticas,
            "historial": historial
        }
        
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(datos_exportacion, f, indent=2, ensure_ascii=False)
        
        return archivo
    
    def guardar_preferencia(self, clave: str, valor: str):
        """Guardar preferencia de usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT OR REPLACE INTO preferencias (clave, valor) VALUES (?, ?)",
            (clave, valor)
        )
        
        conn.commit()
        conn.close()
    
    def obtener_preferencia(self, clave: str, default: str = "") -> str:
        """Obtener preferencia de usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT valor FROM preferencias WHERE clave = ?", (clave,))
        resultado = cursor.fetchone()
        conn.close()
        
        return resultado[0] if resultado else default