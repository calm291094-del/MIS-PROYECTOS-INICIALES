# apis/internet_detector.py
"""
Detector de conexión a internet y gestor de APIs gratuitas
"""

import socket
import urllib.request
import urllib.error
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
import threading
import time


class InternetDetector:
    """Detecta si hay conexión a internet"""
    
    def __init__(self):
        self.is_connected = False
        self.last_check = None
        self.test_urls = [
            "http://www.google.com",
            "http://www.cloudflare.com",
            "http://www.duckduckgo.com"
        ]
        self._monitoring = False
        self._monitor_thread = None
    
    def check_connection(self) -> bool:
        """Verifica conexión a internet"""
        for url in self.test_urls:
            try:
                urllib.request.urlopen(url, timeout=3)
                self.is_connected = True
                self.last_check = datetime.now()
                return True
            except:
                continue
        
        self.is_connected = False
        self.last_check = datetime.now()
        return False
    
    def start_monitoring(self, interval_seconds: int = 60):
        """Inicia monitoreo continuo de conexión"""
        if self._monitoring:
            return
        
        self._monitoring = True
        
        def monitor():
            while self._monitoring:
                self.check_connection()
                time.sleep(interval_seconds)
        
        self._monitor_thread = threading.Thread(target=monitor, daemon=True)
        self._monitor_thread.start()
        print("🌐 Monitoreo de internet iniciado")
    
    def stop_monitoring(self):
        """Detiene monitoreo"""
        self._monitoring = False
    
    def get_status(self) -> Dict:
        """Estado de conexión"""
        return {
            "connected": self.is_connected,
            "last_check": self.last_check.isoformat() if self.last_check else None,
            "monitoring": self._monitoring
        }


# ============ APIs GRATUITAS (SIN KEYS) ============

class FreeAPIManager:
    """
    Gestor de APIs gratuitas que no requieren API keys
    Obtiene información de fuentes públicas
    """
    
    def __init__(self, internet_detector: InternetDetector):
        self.internet = internet_detector
        self.cache = {}  # Cache para evitar llamadas repetitivas
        self.cache_ttl = 300  # 5 minutos
    
    def _is_cache_valid(self, key: str) -> bool:
        """Verifica si cache es válido"""
        if key not in self.cache:
            return False
        return (datetime.now() - self.cache[key]['timestamp']).seconds < self.cache_ttl
    
    def _get_from_cache(self, key: str) -> Optional[Any]:
        """Obtiene de cache"""
        if self._is_cache_valid(key):
            return self.cache[key]['data']
        return None
    
    def _set_cache(self, key: str, data: Any):
        """Guarda en cache"""
        self.cache[key] = {
            'data': data,
            'timestamp': datetime.now()
        }
    
    async def get_public_holidays_cuba(self) -> List[Dict]:
        """Obtiene días festivos de Cuba (API pública)"""
        if not self.internet.is_connected:
            return []
        
        cache_key = "cuba_holidays"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            # Calendario público de días festivos
            # Fuente: API gratuita sin key
            url = "https://date.nager.at/api/v3/PublicHolidays/2025/CU"
            
            req = urllib.request.Request(url, headers={'User-Agent': 'AgentEmpresa/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                
                holidays = []
                for h in data[:12]:  # Limitar a 12
                    holidays.append({
                        "name": h.get("localName", h.get("name", "Desconocido")),
                        "date": h.get("date"),
                        "type": "feriado"
                    })
                
                self._set_cache(cache_key, holidays)
                return holidays
        except Exception as e:
            print(f"⚠️ Error obteniendo días festivos: {e}")
            return []
    
    async def get_exchange_rate_usd_cup(self) -> Optional[Dict]:
        """Obtiene tipo de cambio USD/CUP de fuentes públicas"""
        if not self.internet.is_connected:
            return None
        
        cache_key = "exchange_rate"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            # API pública del Banco Central de Cuba (simulada)
            # En realidad, usamos una API de cambio gratuita
            url = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json"
            
            req = urllib.request.Request(url, headers={'User-Agent': 'AgentEmpresa/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                
                # Buscar tasa CUP (Cuban Peso)
                cup_rate = data.get("usd", {}).get("cup")
                
                if cup_rate:
                    result = {
                        "usd_to_cup": cup_rate,
                        "source": "currency-api",
                        "timestamp": datetime.now().isoformat()
                    }
                    self._set_cache(cache_key, result)
                    return result
        except:
            pass
        
        # Fallback: tasa estimada
        return {
            "usd_to_cup": 24.0,  # Tasa estimada
            "source": "estimated",
            "timestamp": datetime.now().isoformat()
        }
    
    async def get_news_cuba(self, category: str = "general") -> List[Dict]:
        """Obtiene noticias sobre Cuba (RSS feeds gratuitos)"""
        if not self.internet.is_connected:
            return []
        
        cache_key = f"news_{category}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            # RSS feeds públicos sobre Cuba
            import xml.etree.ElementTree as ET
            
            feeds = {
                "general": "http://www.cubadebate.cu/feed/",
                "economia": "http://www.cubadebate.cu/category/economia/feed/",
                "tecnologia": "http://www.cubadebate.cu/category/tecnologia/feed/",
            }
            
            feed_url = feeds.get(category, feeds["general"])
            
            req = urllib.request.Request(feed_url, headers={'User-Agent': 'AgentEmpresa/1.0'})
            with urllib.request.urlopen(req, timeout=8) as response:
                content = response.read()
                root = ET.fromstring(content)
                
                news = []
                for item in root.findall('.//item')[:5]:
                    title = item.find('title')
                    link = item.find('link')
                    pub_date = item.find('pubDate')
                    
                    if title is not None and title.text:
                        news.append({
                            "title": title.text,
                            "link": link.text if link is not None else "",
                            "date": pub_date.text if pub_date is not None else "",
                            "category": category
                        })
                
                self._set_cache(cache_key, news)
                return news
        except Exception as e:
            print(f"⚠️ Error obteniendo noticias: {e}")
            return []
    
    async def get_cuban_laws_search(self, query: str) -> List[Dict]:
        """Busca información sobre leyes cubanas en fuentes públicas"""
        if not self.internet.is_connected:
            return []
        
        cache_key = f"laws_{query[:30]}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        # Base de conocimiento local de leyes cubanas
        laws_db = {
            "salario": {
                "title": "Salario mínimo en Cuba",
                "info": "El salario mínimo en Cuba está establecido por el Ministerio de Trabajo y Seguridad Social. En 2024, el salario mínimo es de 2100 CUP mensuales."
            },
            "vacaciones": {
                "title": "Derecho a vacaciones en Cuba",
                "info": "Según el Código de Trabajo cubano, los trabajadores tienen derecho a 30 días calendario de vacaciones anuales."
            },
            "jubilacion": {
                "title": "Jubilación en Cuba",
                "info": "La edad de jubilación en Cuba es 60 años para hombres y 55 para mujeres, con 25 años de aportes para hombres y 20 para mujeres."
            },
            "inversion": {
                "title": "Inversión extranjera en Cuba",
                "info": "La Ley 118/2014 de Inversión Extranjera regula la inversión en Cuba, ofreciendo beneficios fiscales y zonas especiales."
            },
            "ciberdelito": {
                "title": "Delitos informáticos en Cuba",
                "info": "El Artículo 279 del Código Penal cubano tipifica los delitos informáticos con penas de privación de libertad."
            }
        }
        
        results = []
        query_lower = query.lower()
        
        for key, law in laws_db.items():
            if key in query_lower or any(word in query_lower for word in key.split()):
                results.append({
                    "title": law["title"],
                    "info": law["info"],
                    "source": "conocimiento_local",
                    "relevance": 0.8
                })
        
        # Limitar resultados
        self._set_cache(cache_key, results[:5])
        return results[:5]
    
    async def get_weather_cuba(self, city: str = "La Habana") -> Optional[Dict]:
        """Obtiene información del clima (API pública)"""
        if not self.internet.is_connected:
            return None
        
        cache_key = f"weather_{city}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            # API pública de clima sin key
            url = f"https://wttr.in/{city}?format=j1"
            
            req = urllib.request.Request(url, headers={'User-Agent': 'AgentEmpresa/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                
                current = data.get("current_condition", [{}])[0]
                
                result = {
                    "city": city,
                    "temperature": current.get("temp_C", "N/A"),
                    "humidity": current.get("humidity", "N/A"),
                    "description": current.get("weatherDesc", [{}])[0].get("value", ""),
                    "wind_speed": current.get("windspeedKmph", "N/A"),
                    "timestamp": datetime.now().isoformat()
                }
                
                self._set_cache(cache_key, result)
                return result
        except Exception as e:
            print(f"⚠️ Error obteniendo clima: {e}")
            return None
    
    async def get_definition(self, word: str) -> Optional[str]:
        """Obtiene definición de una palabra (API pública)"""
        if not self.internet.is_connected:
            return None
        
        cache_key = f"definition_{word}"
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            # API gratuita de definiciones
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            
            req = urllib.request.Request(url, headers={'User-Agent': 'AgentEmpresa/1.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                
                if data and len(data) > 0:
                    definition = data[0].get("meanings", [{}])[0].get("definitions", [{}])[0].get("definition", "")
                    if definition:
                        self._set_cache(cache_key, definition)
                        return definition
        except:
            pass
        
        return None