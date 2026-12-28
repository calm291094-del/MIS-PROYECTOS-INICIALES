# apis/knowledge_enricher.py
"""
Enriquece el conocimiento de los agentes automáticamente
Usa internet cuando está disponible
"""

import threading
import time
from datetime import datetime
from pathlib import Path
import json
from typing import Dict, List, Optional

from apis.internet_detector import InternetDetector, FreeAPIManager
from apis.web_scraper import WebScraper


class KnowledgeEnricher:
    """
    Enriquece automáticamente el conocimiento de los agentes
    Cada cierto tiempo busca nueva información relevante
    """
    
    def __init__(self, ceo_agent):
        self.ceo = ceo_agent
        self.internet = InternetDetector()
        self.api_manager = FreeAPIManager(self.internet)
        self.scraper = WebScraper()
        
        self.enriched_knowledge = []
        self.running = False
        self.enrich_thread = None
        
        # Temas de interés para enriquecer
        self.topics_of_interest = [
            "leyes cubanas actualizadas",
            "economía Cuba 2025",
            "ciberseguridad Cuba",
            "inversión extranjera Cuba",
            "tecnología Cuba",
            "turismo Cuba"
        ]
        
        # Archivo para guardar aprendizaje
        self.knowledge_file = Path("./data/enriched_knowledge.json")
        self.knowledge_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_knowledge()
    
    def _load_knowledge(self):
        """Carga conocimiento enriquecido guardado"""
        if self.knowledge_file.exists():
            try:
                with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                    self.enriched_knowledge = json.load(f)
            except:
                pass
    
    def _save_knowledge(self):
        """Guarda conocimiento enriquecido"""
        with open(self.knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(self.enriched_knowledge[-100:], f, indent=2, ensure_ascii=False)
    
    def start_enrichment(self, interval_minutes: int = 30):
        """Inicia el enriquecimiento automático"""
        if self.running:
            return
        
        # Iniciar monitoreo de internet
        self.internet.start_monitoring()
        
        self.running = True
        
        def enrich_loop():
            while self.running:
                try:
                    if self.internet.is_connected:
                        self.run_enrichment_cycle()
                    else:
                        print("🌐 Sin conexión a internet. Esperando...")
                    
                    time.sleep(interval_minutes * 60)
                except Exception as e:
                    print(f"⚠️ Error en enriquecimiento: {e}")
                    time.sleep(60)
        
        self.enrich_thread = threading.Thread(target=enrich_loop, daemon=True)
        self.enrich_thread.start()
        print("📚 Enriquecimiento automático de conocimiento iniciado")
    
    def stop_enrichment(self):
        """Detiene el enriquecimiento"""
        self.running = False
        self.internet.stop_monitoring()
    
    def run_enrichment_cycle(self):
        """Ejecuta un ciclo completo de enriquecimiento"""
        print("🔄 Iniciando ciclo de enriquecimiento de conocimiento...")
        
        new_knowledge = []
        
        # 1. Obtener días festivos de Cuba
        holidays = self._run_async(self.api_manager.get_public_holidays_cuba())
        for h in holidays:
            new_knowledge.append({
                "type": "feriado",
                "content": f"{h['name']} - {h['date']}",
                "source": "api_publica",
                "timestamp": datetime.now().isoformat()
            })
        
        # 2. Obtener tipo de cambio
        exchange = self._run_async(self.api_manager.get_exchange_rate_usd_cup())
        if exchange:
            new_knowledge.append({
                "type": "economia",
                "content": f"Tipo de cambio USD/CUP: {exchange.get('usd_to_cup', 'N/A')}",
                "source": exchange.get('source', 'api'),
                "timestamp": datetime.now().isoformat()
            })
        
        # 3. Obtener noticias de Cuba
        news = self._run_async(self.api_manager.get_news_cuba("general"))
        for n in news[:3]:
            new_knowledge.append({
                "type": "noticia",
                "content": n.get('title', ''),
                "source": n.get('link', 'api_rss'),
                "timestamp": datetime.now().isoformat()
            })
        
        # 4. Buscar en Wikipedia temas relevantes
        for topic in self.topics_of_interest[:2]:
            wiki_info = self.scraper.search_wikipedia(topic)
            if wiki_info:
                new_knowledge.append({
                    "type": "conocimiento",
                    "topic": topic,
                    "content": wiki_info[:500],
                    "source": "wikipedia",
                    "timestamp": datetime.now().isoformat()
                })
        
        # 5. Agregar a la memoria colaborativa de los agentes
        for knowledge in new_knowledge:
            self._add_to_agent_memory(knowledge)
        
        self.enriched_knowledge.extend(new_knowledge)
        self._save_knowledge()
        
        print(f"✅ Enriquecimiento completado: {len(new_knowledge)} nuevos aprendizajes")
    
    def _run_async(self, coro):
        """Ejecuta corrutina de forma síncrona"""
        import asyncio
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(coro)
        except:
            return None
    
    def _add_to_agent_memory(self, knowledge: Dict):
        """Agrega conocimiento a la memoria de los agentes"""
        if not self.ceo:
            return
        
        content = knowledge.get('content', '')
        if not content:
            return
        
        # Agregar a memoria colaborativa
        if hasattr(self.ceo, 'collab_memory'):
            self.ceo.collab_memory.add_fact(
                content[:300],
                "KnowledgeEnricher",
                category=knowledge.get('type', 'info_general')
            )
        
        # Si hay CEO, también aprender
        if hasattr(self.ceo, 'adaptive_memory'):
            self.ceo.adaptive_memory.remember(
                knowledge.get('topic', knowledge.get('type', 'info')),
                content[:500],
                importance=3  # Alta importancia
            )
        
        print(f"📚 Agente aprendió: {content[:100]}...")
    
    def get_enriched_knowledge(self, limit: int = 20) -> List[Dict]:
        """Obtiene conocimiento enriquecido reciente"""
        return self.enriched_knowledge[-limit:]
    
    def search_enriched_knowledge(self, query: str) -> List[Dict]:
        """Busca en conocimiento enriquecido"""
        query_lower = query.lower()
        results = []
        
        for k in self.enriched_knowledge:
            content = k.get('content', '').lower()
            if query_lower in content or any(word in content for word in query_lower.split()):
                results.append(k)
        
        return results[:5]