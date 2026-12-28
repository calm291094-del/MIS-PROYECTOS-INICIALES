# apis/web_scraper.py
"""
Web scraper para obtener información automáticamente
Sin necesidad de APIs keys
"""

import urllib.request
import urllib.parse
import json
import re
from typing import List, Dict, Optional
from html.parser import HTMLParser
from datetime import datetime


class SimpleHTMLParser(HTMLParser):
    """Parser simple de HTML para extraer texto"""
    
    def __init__(self):
        super().__init__()
        self.text = []
        self.skip_tags = {'script', 'style', 'meta', 'link', 'noscript'}
        self.current_tag = None
    
    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
    
    def handle_endtag(self, tag):
        self.current_tag = None
    
    def handle_data(self, data):
        if self.current_tag not in self.skip_tags:
            text = data.strip()
            if text:
                self.text.append(text)
    
    def get_text(self) -> str:
        return ' '.join(self.text)


class WebScraper:
    """
    Extrae información de páginas web públicas
    Para enriquecer conocimiento de agentes
    """
    
    def __init__(self):
        self.user_agent = 'AgentEmpresa/1.0 (Educational Purpose)'
        self.cache = {}
        self.cache_ttl = 3600  # 1 hora
    
    def _get_cache_key(self, url: str) -> str:
        return f"scrape_{hash(url)}"
    
    def _is_cache_valid(self, key: str) -> bool:
        if key not in self.cache:
            return False
        return (datetime.now() - self.cache[key]['timestamp']).seconds < self.cache_ttl
    
    def _get_from_cache(self, url: str) -> Optional[str]:
        key = self._get_cache_key(url)
        if self._is_cache_valid(key):
            return self.cache[key]['data']
        return None
    
    def _set_cache(self, url: str, data: str):
        key = self._get_cache_key(url)
        self.cache[key] = {
            'data': data,
            'timestamp': datetime.now()
        }
    
    def scrape_url(self, url: str, timeout: int = 10) -> Optional[str]:
        """Scrapea una URL y extrae texto limpio"""
        # Verificar cache
        cached = self._get_from_cache(url)
        if cached:
            return cached
        
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': self.user_agent}
            )
            
            with urllib.request.urlopen(req, timeout=timeout) as response:
                html = response.read().decode('utf-8', errors='ignore')
                
                # Extraer texto limpio
                parser = SimpleHTMLParser()
                parser.feed(html)
                text = parser.get_text()
                
                # Limpiar texto (eliminar múltiples espacios)
                text = re.sub(r'\s+', ' ', text).strip()
                
                # Limitar longitud
                if len(text) > 5000:
                    text = text[:5000] + "..."
                
                self._set_cache(url, text)
                return text
                
        except Exception as e:
            print(f"⚠️ Error scraping {url}: {e}")
            return None
    
    def search_wikipedia(self, query: str) -> Optional[str]:
        """Busca en Wikipedia de forma gratuita"""
        # Codificar query para URL
        encoded_query = urllib.parse.quote(query)
        
        # API de Wikipedia sin key
        url = f"https://es.wikipedia.org/api/rest_v1/page/summary/{encoded_query}"
        
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': self.user_agent}
            )
            
            with urllib.request.urlopen(req, timeout=8) as response:
                data = json.loads(response.read().decode())
                
                if 'extract' in data:
                    return data['extract']
                elif 'title' in data and 'description' in data:
                    return f"{data['title']}: {data.get('description', '')}"
                return None
                
        except Exception as e:
            # Intentar búsqueda alternativa
            search_url = f"https://es.wikipedia.org/w/api.php?action=query&list=search&srsearch={encoded_query}&format=json"
            
            try:
                req = urllib.request.Request(search_url, headers={'User-Agent': self.user_agent})
                with urllib.request.urlopen(req, timeout=8) as response:
                    data = json.loads(response.read().decode())
                    
                    if 'query' in data and 'search' in data['query'] and data['query']['search']:
                        return f"Información sobre {query}: Se encontraron resultados en Wikipedia. (Sugiero visitar el sitio directamente para más detalles)"
            except:
                pass
            
            return None
    
    def search_duckduckgo(self, query: str) -> List[Dict]:
        """Realiza búsqueda en DuckDuckGo (API gratuita)"""
        encoded_query = urllib.parse.quote(query)
        url = f"https://api.duckduckgo.com/?q={encoded_query}&format=json&no_html=1&skip_disambig=1"
        
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': self.user_agent}
            )
            
            with urllib.request.urlopen(req, timeout=8) as response:
                data = json.loads(response.read().decode())
                
                results = []
                
                # Abstract
                if data.get('Abstract'):
                    results.append({
                        'title': data.get('Heading', 'Resultado'),
                        'content': data.get('Abstract'),
                        'source': data.get('AbstractURL', '')
                    })
                
                # Related Topics
                for topic in data.get('RelatedTopics', [])[:3]:
                    if 'Text' in topic and 'FirstURL' in topic:
                        results.append({
                            'title': topic.get('Text', '')[:50],
                            'content': topic.get('Text', ''),
                            'source': topic.get('FirstURL', '')
                        })
                
                return results
                
        except Exception as e:
            print(f"⚠️ Error en búsqueda DuckDuckGo: {e}")
            return []
    
    def get_cuban_news(self) -> List[Dict]:
        """Obtiene noticias recientes de Cuba"""
        news = []
        
        # Fuentes RSS de Cuba
        rss_sources = [
            ("Cubadebate", "http://www.cubadebate.cu/feed/"),
            ("Granma", "http://www.granma.cu/feed"),
            ("ONAT", "http://www.onat.gob.cu/feed"),
        ]
        
        for source_name, feed_url in rss_sources:
            try:
                import xml.etree.ElementTree as ET
                
                req = urllib.request.Request(feed_url, headers={'User-Agent': self.user_agent})
                with urllib.request.urlopen(req, timeout=10) as response:
                    content = response.read()
                    root = ET.fromstring(content)
                    
                    for item in root.findall('.//item')[:2]:
                        title = item.find('title')
                        link = item.find('link')
                        
                        if title is not None and title.text:
                            news.append({
                                'source': source_name,
                                'title': title.text,
                                'link': link.text if link is not None else '',
                                'date': datetime.now().isoformat()
                            })
            except:
                continue
        
        return news[:10]