# AgentTrabajadores/architect_agent.py
"""
Agente Arquitecto de Software
Diseña sistemas, toma decisiones técnicas, planifica features
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum


class ArchitecturePattern(Enum):
    """Patrones de arquitectura disponibles"""
    MVC = "Model-View-Controller"
    MICROSERVICES = "Microservicios"
    MONOLITHIC = "Monolítico"
    EVENT_DRIVEN = "Event-Driven"
    LAYERED = "Arquitectura por Capas"
    HEXAGONAL = "Arquitectura Hexagonal"
    CLEAN = "Arquitectura Limpia"
    SERVERLESS = "Serverless"
    CQRS = "CQRS (Command Query Responsibility Segregation)"
    EVENT_SOURCING = "Event Sourcing"


class TechnologyStack(Enum):
    """Stacks tecnológicos disponibles"""
    # Backend
    PYTHON_FASTAPI = "Python + FastAPI"
    PYTHON_FLASK = "Python + Flask"
    PYTHON_DJANGO = "Python + Django"
    NODE_EXPRESS = "Node.js + Express"
    NODE_NEST = "Node.js + NestJS"
    JAVA_SPRING = "Java + Spring Boot"
    GO_GIN = "Go + Gin"
    
    # Bases de datos
    DATABASE_SQLITE = "SQLite"
    DATABASE_POSTGRES = "PostgreSQL"
    DATABASE_MYSQL = "MySQL"
    DATABASE_MONGO = "MongoDB"
    DATABASE_REDIS = "Redis"
    
    # Frontend
    REACT = "React"
    VUE = "Vue.js"
    ANGULAR = "Angular"
    NEXTJS = "Next.js"
    
    # Infraestructura
    DOCKER = "Docker"
    KUBERNETES = "Kubernetes"
    AWS = "AWS"
    GCP = "Google Cloud Platform"
    AZURE = "Azure"


class SoftwareArchitect:
    """
    Agente Arquitecto de Software
    Capacidades:
    - Diseño de arquitectura de sistemas
    - Selección de tecnologías
    - Planificación de sprints
    - Decisiones técnicas documentadas
    - Análisis de riesgos
    - Generación de diagramas (textuales)
    """
    
    def __init__(self, name: str = "Architect"):
        self.name = name
        self.role = "Arquitecto de Software Senior"
        self.experience_years = 12
        
        # Base de conocimiento arquitectónico
        self.architecture_knowledge = {
            "python_projects": {
                "pequeño": {
                    "pattern": ArchitecturePattern.MONOLITHIC,
                    "stack": [TechnologyStack.PYTHON_FLASK, TechnologyStack.DATABASE_SQLITE],
                    "description": "Aplicación simple y autónoma. Ideal para prototipos y MVPs.",
                    "pros": ["Fácil de desarrollar", "Rápido despliegue", "Bajo costo inicial"],
                    "cons": ["Escalabilidad limitada", "Acoplamiento alto"],
                    "structure": """
proyecto/
├── app.py                 # Punto de entrada
├── requirements.txt
├── config.py              # Configuración
├── models.py              # Modelos de datos
├── services.py            # Lógica de negocio
├── routes.py              # Endpoints
├── utils.py               # Utilidades
└── tests/                 # Pruebas unitarias
"""
                },
                "mediano": {
                    "pattern": ArchitecturePattern.LAYERED,
                    "stack": [TechnologyStack.PYTHON_FASTAPI, TechnologyStack.DATABASE_POSTGRES, TechnologyStack.DOCKER],
                    "description": "Separación clara de responsabilidades. Ideal para aplicaciones empresariales.",
                    "pros": ["Mantenibilidad", "Escalabilidad horizontal", "Separación de concerns"],
                    "cons": ["Mayor complejidad inicial", "Más código boilerplate"],
                    "structure": """
proyecto/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── users.py
│   │   │   ├── products.py
│   │   │   └── orders.py
│   │   └── middleware/
│   │       ├── auth.py
│   │       └── logging.py
│   ├── core/
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   └── security.py
│   ├── models/
│   │   ├── entities.py
│   │   └── schemas.py
│   ├── services/
│   │   ├── user_service.py
│   │   └── business_logic.py
│   ├── repositories/
│   │   └── database.py
│   └── utils/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
"""
                },
                "grande": {
                    "pattern": ArchitecturePattern.MICROSERVICES,
                    "stack": [TechnologyStack.PYTHON_FASTAPI, TechnologyStack.DATABASE_POSTGRES, 
                              TechnologyStack.DOCKER, TechnologyStack.KUBERNETES, "RabbitMQ", "Redis"],
                    "description": "Servicios independientes. Ideal para sistemas complejos y escalables.",
                    "pros": ["Escalabilidad extrema", "Despliegue independiente", "Tolerancia a fallos"],
                    "cons": ["Complejidad operacional", "Latencia de red", "Consistencia distribuida"],
                    "structure": """
proyecto/
├── api-gateway/
│   ├── main.py
│   ├── routes/
│   └── Dockerfile
├── auth-service/
│   ├── main.py
│   ├── models/
│   ├── services/
│   └── Dockerfile
├── user-service/
│   ├── main.py
│   ├── models/
│   ├── services/
│   └── Dockerfile
├── business-service/
│   ├── main.py
│   ├── models/
│   ├── services/
│   └── Dockerfile
├── notification-service/
│   ├── main.py
│   └── Dockerfile
├── shared-libs/
│   └── common/
├── docker-compose.yml
├── kubernetes/
│   ├── deployments/
│   ├── services/
│   └── ingress.yaml
└── README.md
"""
                }
            },
            "patrones_diseno": {
                "singleton": {
                    "descripcion": "Garantiza una única instancia de una clase",
                    "uso": "Configuración global, conexiones de base de datos",
                    "codigo": """
class Singleton:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
"""
                },
                "factory": {
                    "descripcion": "Crea objetos sin exponer la lógica de instanciación",
                    "uso": "Sistemas de plugins, creación de objetos complejos",
                    "codigo": """
class Factory:
    @staticmethod
    def create(type_name):
        if type_name == "type1":
            return Type1()
        elif type_name == "type2":
            return Type2()
        raise ValueError(f"Unknown type: {type_name}")
"""
                },
                "observer": {
                    "descripcion": "Notifica cambios a múltiples objetos",
                    "uso": "Eventos, notificaciones, sistemas de publicación/suscripción",
                    "codigo": """
class Observer:
    def update(self, data):
        pass

class Subject:
    def __init__(self):
        self._observers = []
    
    def attach(self, observer):
        self._observers.append(observer)
    
    def notify(self, data):
        for observer in self._observers:
            observer.update(data)
"""
                },
                "repository": {
                    "descripcion": "Abstrae el acceso a datos",
                    "uso": "Aislamiento de base de datos, testing",
                    "codigo": """
class Repository:
    def __init__(self, db_session):
        self.db = db_session
    
    def get(self, id):
        return self.db.query(Model).filter_by(id=id).first()
    
    def save(self, entity):
        self.db.add(entity)
        self.db.commit()
"""
                },
                "dependency_injection": {
                    "descripcion": "Inyecta dependencias en lugar de crearlas internamente",
                    "uso": "Desacoplamiento, testing, flexibilidad",
                    "codigo": """
class Service:
    def __init__(self, repository):
        self.repository = repository
    
    def process(self, data):
        return self.repository.save(data)
"""
                }
            },
            "decisiones_tecnicas": {
                "rest_vs_graphql": {
                    "rest": "Simple, cacheable, amplio soporte. Ideal para APIs públicas.",
                    "graphql": "Flexible, múltiples recursos, tipado fuerte. Ideal para clientes complejos.",
                    "recomendacion": "Usar REST para APIs simples, GraphQL cuando hay múltiples tipos de clientes"
                },
                "sql_vs_nosql": {
                    "sql": "Datos relacionales, ACID, consultas complejas. Ideal para transacciones.",
                    "nosql": "Escalabilidad horizontal, esquema flexible, alta velocidad. Ideal para grandes volúmenes.",
                    "recomendacion": "SQL para datos estructurados y consistentes, NoSQL para datos no estructurados y escala"
                },
                "sync_vs_async": {
                    "sync": "Simple, bloqueante, fácil de depurar. Ideal para operaciones cortas.",
                    "async": "No bloqueante, mayor concurrencia, complejidad. Ideal para I/O intensivo.",
                    "recomendacion": "Async para APIs con muchas conexiones, Sync para operaciones CPU intensivas"
                }
            }
        }
        
        # Proyectos diseñados
        self.designed_projects: List[Dict] = []
        self.decision_log: List[Dict] = []
        self.suggested_improvements: List[Dict] = []
        
        # Palabras clave para enrutamiento
        self.keywords = ["arquitectura", "diseño", "estructura", "tecnología", "stack", 
                        "patrón", "escalabilidad", "rendimiento", "decision", "tecnica"]
    
    async def design_architecture(self, requirements: str, scale: str = "mediano") -> Dict[str, Any]:
        """
        Diseña arquitectura completa basada en requisitos
        scale: pequeño, mediano, grande
        """
        print(f"🏗️ {self.name}: Diseñando arquitectura para: {requirements[:100]}...")
        
        # Validar escala
        if scale not in ["pequeño", "mediano", "grande"]:
            scale = "mediano"
        
        # Analizar requisitos
        analysis = self._analyze_requirements(requirements)
        
        # Seleccionar patrón de arquitectura
        pattern_info = self._select_architecture_pattern(analysis, scale)
        
        # Seleccionar stack tecnológico
        tech_stack = self._select_technology_stack(analysis, scale)
        
        # Diseñar estructura de directorios
        structure = self._design_directory_structure(scale, analysis.get("project_type", "general"))
        
        # Planificar componentes
        components = self._plan_components(analysis, scale)
        
        # Análisis de riesgos
        risks = self._analyze_risks(scale, tech_stack, analysis)
        
        # Métricas estimadas
        metrics = self._estimate_metrics(components, scale)
        
        # Generar documentación de arquitectura
        documentation = self._generate_architecture_doc(
            requirements, pattern_info, tech_stack, structure, components, risks, metrics
        )
        
        # Planificar sprints iniciales
        sprints = self._plan_initial_sprints(components)
        
        architecture = {
            "project_name": analysis.get("project_name", "Nuevo Proyecto"),
            "scale": scale,
            "pattern": pattern_info["name"],
            "pattern_description": pattern_info["description"],
            "technology_stack": [s.value if hasattr(s, 'value') else s for s in tech_stack],
            "directory_structure": structure,
            "components": components,
            "risks": risks,
            "metrics": metrics,
            "documentation": documentation,
            "initial_sprints": sprints,
            "estimated_time_weeks": metrics.get("estimated_weeks", 4)
        }
        
        # Guardar diseño
        self.designed_projects.append({
            "timestamp": datetime.now().isoformat(),
            "requirements": requirements[:200],
            "scale": scale,
            "architecture": architecture
        })
        
        return architecture
    
    def _analyze_requirements(self, requirements: str) -> Dict:
        """Analiza requisitos del proyecto"""
        req_lower = requirements.lower()
        
        # Detectar tipo de proyecto
        project_type = "general"
        if "web" in req_lower or "api" in req_lower:
            project_type = "web"
        elif "movil" in req_lower or "mobile" in req_lower or "android" in req_lower or "ios" in req_lower:
            project_type = "mobile"
        elif "data" in req_lower or "analytics" in req_lower or "big data" in req_lower:
            project_type = "data"
        elif "microservicio" in req_lower or "microservicios" in req_lower:
            project_type = "microservices"
        
        analysis = {
            "project_type": project_type,
            "project_name": self._extract_project_name(requirements),
            "has_database": any(word in req_lower for word in ["database", "base de datos", "sql", "mongodb", "postgres"]),
            "has_api": any(word in req_lower for word in ["api", "endpoint", "rest", "graphql"]),
            "has_auth": any(word in req_lower for word in ["auth", "autenticación", "login", "usuario", "permiso"]),
            "real_time": any(word in req_lower for word in ["tiempo real", "real-time", "websocket", "sockets"]),
            "file_processing": any(word in req_lower for word in ["archivo", "file", "documento", "pdf", "imagen"]),
            "concurrency": any(word in req_lower for word in ["concurrente", "async", "asincrono", "multihilo"]),
            "high_availability": any(word in req_lower for word in ["alta disponibilidad", "99.9", "redundancia"]),
            "complexity": self._estimate_complexity(requirements),
            "estimated_users": self._estimate_users(requirements)
        }
        
        return analysis
    
    def _extract_project_name(self, requirements: str) -> str:
        """Extrae nombre de proyecto de requisitos"""
        patterns = [
            r'proyecto (llamado|llamada|nombre)\s*["\']?(\w+)',
            r'nombre["\']?\s*[:]\s*["\']?(\w+)',
            r'["\'](\w+)["\']\s*(?:es|será|seria)',
            r'sistema de (\w+)',
            r'aplicación de (\w+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, requirements.lower())
            if match:
                name = match.group(1) if len(match.groups()) == 1 else match.group(2)
                return name.capitalize()
        
        return "NuevoProyecto"
    
    def _estimate_complexity(self, requirements: str) -> str:
        """Estima complejidad del proyecto"""
        words = len(requirements.split())
        if words < 20:
            return "baja"
        elif words < 50:
            return "media"
        else:
            return "alta"
    
    def _estimate_users(self, requirements: str) -> str:
        """Estima número de usuarios concurrentes"""
        req_lower = requirements.lower()
        
        if "1000" in req_lower or "mil" in req_lower:
            return "1000+"
        elif "500" in req_lower:
            return "500-1000"
        elif "100" in req_lower or "cien" in req_lower:
            return "100-500"
        else:
            return "0-100"
    
    def _select_architecture_pattern(self, analysis: Dict, scale: str) -> Dict:
        """Selecciona patrón de arquitectura apropiado"""
        
        patterns = {
            "pequeño": {
                "pattern": ArchitecturePattern.MONOLITHIC,
                "description": "Aplicación simple y autónoma. Fácil de desarrollar y desplegar. Ideal para MVPs y proyectos pequeños."
            },
            "mediano": {
                "pattern": ArchitecturePattern.LAYERED,
                "description": "Separación clara de responsabilidades (presentación, lógica, datos). Fácil de mantener y testear."
            },
            "grande": {
                "pattern": ArchitecturePattern.MICROSERVICES,
                "description": "Servicios independientes y desacoplados. Máxima escalabilidad y tolerancia a fallos."
            }
        }
        
        # Ajustes según requisitos específicos
        if analysis.get("real_time"):
            patterns["mediano"]["pattern"] = ArchitecturePattern.EVENT_DRIVEN
            patterns["mediano"]["description"] = "Basada en eventos para manejo en tiempo real. Ideal para notificaciones y streaming."
        
        if analysis.get("high_availability") and scale == "grande":
            patterns["grande"]["pattern"] = ArchitecturePattern.MICROSERVICES
        
        if analysis.get("project_type") == "web" and scale == "grande":
            patterns["grande"]["pattern"] = ArchitecturePattern.CLEAN
            patterns["grande"]["description"] = "Arquitectura limpia con máxima separación de dependencias. Ideal para proyectos a largo plazo."
        
        selected = patterns.get(scale, patterns["mediano"])
        
        return {
            "name": selected["pattern"].value,
            "description": selected["description"]
        }
    
    def _select_technology_stack(self, analysis: Dict, scale: str) -> List:
        """Selecciona stack tecnológico"""
        stack = []
        
        # Selección de backend
        if analysis["concurrency"] or analysis["real_time"]:
            stack.append(TechnologyStack.PYTHON_FASTAPI)
        elif analysis["complexity"] == "alta":
            stack.append(TechnologyStack.PYTHON_DJANGO)
        else:
            stack.append(TechnologyStack.PYTHON_FLASK)
        
        # Selección de base de datos
        if analysis["has_database"]:
            if scale == "grande":
                stack.append(TechnologyStack.DATABASE_POSTGRES)
            elif analysis["real_time"]:
                stack.append(TechnologyStack.DATABASE_REDIS)
            else:
                stack.append(TechnologyStack.DATABASE_SQLITE)
        
        # Selección de frontend
        if analysis["has_api"] and scale != "pequeño":
            stack.append(TechnologyStack.REACT)
        
        # Infraestructura
        if scale == "grande":
            stack.append(TechnologyStack.DOCKER)
            stack.append(TechnologyStack.KUBERNETES)
        elif scale == "mediano":
            stack.append(TechnologyStack.DOCKER)
        
        return stack
    
    def _design_directory_structure(self, scale: str, project_type: str) -> str:
        """Diseña estructura de directorios"""
        if scale == "pequeño":
            return self.architecture_knowledge["python_projects"]["pequeño"]["structure"]
        elif scale == "mediano":
            return self.architecture_knowledge["python_projects"]["mediano"]["structure"]
        else:
            return self.architecture_knowledge["python_projects"]["grande"]["structure"]
    
    def _plan_components(self, analysis: Dict, scale: str) -> List[Dict]:
        """Planifica componentes del sistema"""
        components = []
        
        # Componente base
        components.append({
            "name": "core_config",
            "description": "Configuración central y utilidades base",
            "priority": "alta",
            "estimated_days": 2,
            "dependencies": []
        })
        
        # Base de datos
        if analysis["has_database"]:
            components.append({
                "name": "database_layer",
                "description": "Modelos, migraciones y conexión a base de datos",
                "priority": "alta",
                "estimated_days": 3,
                "dependencies": ["core_config"]
            })
        
        # API
        if analysis["has_api"]:
            components.append({
                "name": "api_endpoints",
                "description": "Endpoints REST API con validación y documentación",
                "priority": "alta",
                "estimated_days": 4,
                "dependencies": ["core_config", "database_layer"] if analysis["has_database"] else ["core_config"]
            })
        
        # Autenticación
        if analysis["has_auth"]:
            components.append({
                "name": "authentication",
                "description": "Sistema de autenticación JWT y autorización",
                "priority": "alta",
                "estimated_days": 3,
                "dependencies": ["database_layer", "api_endpoints"]
            })
        
        # Procesamiento en tiempo real
        if analysis["real_time"]:
            components.append({
                "name": "websocket_handler",
                "description": "Manejo de WebSockets para comunicación en tiempo real",
                "priority": "media",
                "estimated_days": 3,
                "dependencies": ["core_config", "authentication"]
            })
        
        # Procesamiento de archivos
        if analysis["file_processing"]:
            components.append({
                "name": "file_processor",
                "description": "Procesamiento y almacenamiento de archivos",
                "priority": "media",
                "estimated_days": 2,
                "dependencies": ["api_endpoints"]
            })
        
        # Frontend
        if scale in ["mediano", "grande"] and analysis["has_api"]:
            components.append({
                "name": "frontend_ui",
                "description": "Interfaz de usuario React/Vue",
                "priority": "media",
                "estimated_days": 5,
                "dependencies": ["api_endpoints"]
            })
        
        # Pruebas
        components.append({
            "name": "testing_suite",
            "description": "Pruebas unitarias, integración y e2e",
            "priority": "alta",
            "estimated_days": 3,
            "dependencies": [c["name"] for c in components if c["name"] != "testing_suite"]
        })
        
        # Documentación
        components.append({
            "name": "documentation",
            "description": "Documentación API, guías de usuario y despliegue",
            "priority": "media",
            "estimated_days": 2,
            "dependencies": ["api_endpoints", "testing_suite"]
        })
        
        return components
    
    def _analyze_risks(self, scale: str, tech_stack: List, analysis: Dict) -> List[Dict]:
        """Analiza riesgos potenciales"""
        risks = []
        
        # Riesgo de complejidad
        if scale == "grande":
            risks.append({
                "risk": "Alta complejidad de microservicios",
                "mitigation": "Implementar API Gateway, monitoreo centralizado y logging distribuido",
                "probability": "media",
                "impact": "alto"
            })
        
        # Riesgo de base de datos
        if TechnologyStack.DATABASE_POSTGRES in tech_stack:
            risks.append({
                "risk": "Optimización de consultas necesaria para alto rendimiento",
                "mitigation": "Indexar campos de búsqueda, usar connection pooling, implementar caché",
                "probability": "media",
                "impact": "medio"
            })
        
        # Riesgo de tiempo real
        if analysis.get("real_time"):
            risks.append({
                "risk": "Manejo de conexiones WebSocket y escalabilidad",
                "mitigation": "Usar Redis para gestionar sesiones, implementar reconnect automático",
                "probability": "media",
                "impact": "medio"
            })
        
        # Riesgo de autenticación
        if analysis.get("has_auth"):
            risks.append({
                "risk": "Vulnerabilidades de seguridad en autenticación",
                "mitigation": "Implementar JWT con refresh tokens, HTTPS, rate limiting",
                "probability": "baja",
                "impact": "crítico"
            })
        
        # Riesgo de alta disponibilidad
        if analysis.get("high_availability"):
            risks.append({
                "risk": "Asegurar 99.9% de disponibilidad",
                "mitigation": "Implementar replicación de base de datos, balanceadores de carga, health checks",
                "probability": "media",
                "impact": "alto"
            })
        
        return risks
    
    def _estimate_metrics(self, components: List[Dict], scale: str) -> Dict:
        """Estima métricas del proyecto"""
        total_days = sum(c.get("estimated_days", 1) for c in components)
        
        # Estimación de semanas (considerando equipo de 2-3 desarrolladores)
        if scale == "pequeño":
            weeks = max(2, total_days // 10)
            team_size = 2
        elif scale == "mediano":
            weeks = max(4, total_days // 8)
            team_size = 3
        else:
            weeks = max(8, total_days // 5)
            team_size = 5
        
        return {
            "estimated_weeks": weeks,
            "estimated_days": total_days,
            "team_size": team_size,
            "total_components": len(components),
            "high_priority_count": len([c for c in components if c.get("priority") == "alta"]),
            "estimated_lines_of_code": total_days * 100,  # Estimación aproximada
            "technical_debt_estimate": "baja" if scale == "pequeño" else ("media" if scale == "mediano" else "alta")
        }
    
    def _generate_architecture_doc(self, requirements: str, pattern_info: Dict,
                                    tech_stack: List, structure: str,
                                    components: List, risks: List, metrics: Dict) -> str:
        """Genera documentación de arquitectura"""
        
        doc = f"""
╔══════════════════════════════════════════════════════════════════╗
║              📐 DOCUMENTO DE ARQUITECTURA DE SOFTWARE            ║
╠══════════════════════════════════════════════════════════════════╣
║ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}                                 ║
║ Arquitecto: {self.name} (Senior, {self.experience_years} años exp)                   ║
╠══════════════════════════════════════════════════════════════════╣
║                        1. VISIÓN GENERAL                         ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ {requirements[:400]}                                             ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                      2. ARQUITECTURA SELECCIONADA                 ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ Patrón: {pattern_info['name']}                                    ║
║ Descripción: {pattern_info['description'][:60]}...                ║
║                                                                   ║
║ ✅ Ventajas:                                                      ║
"""
        
        # Agregar pros del patrón
        if pattern_info['name'] == "Monolítico":
            doc += "║   • Simple de desarrollar y desplegar                           ║\n"
            doc += "║   • Excelente rendimiento para operaciones locales              ║\n"
            doc += "║   • Fácil de testear end-to-end                                 ║\n"
        elif "Microservicios" in pattern_info['name']:
            doc += "║   • Escalabilidad independiente por servicio                    ║\n"
            doc += "║   • Despliegue y actualización autónomos                        ║\n"
            doc += "║   • Tolerancia a fallos y aislamiento                           ║\n"
        else:
            doc += "║   • Mantenibilidad y organización clara                         ║\n"
            doc += "║   • Reutilización de componentes                                ║\n"
            doc += "║   • Facilita el testing unitario                                ║\n"
        
        doc += f"""
╠══════════════════════════════════════════════════════════════════╣
║                      3. STACK TECNOLÓGICO                        ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for tech in tech_stack:
            tech_name = tech.value if hasattr(tech, 'value') else str(tech)
            doc += f"║ • {tech_name:<56} ║\n"
        
        doc += f"""
╠══════════════════════════════════════════════════════════════════╣
║                    4. ESTRUCTURA DEL PROYECTO                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
{structure}
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                     5. COMPONENTES PRINCIPALES                   ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for comp in components[:8]:
            doc += f"║ 📦 {comp['name']:<20} - {comp['description'][:30]:<30} ║\n"
            doc += f"║    Prioridad: {comp['priority']} | Estimación: {comp['estimated_days']} días    ║\n"
            doc += "║                                                                   ║\n"
        
        doc += f"""
╠══════════════════════════════════════════════════════════════════╣
║                        6. ANÁLISIS DE RIESGOS                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        if risks:
            for risk in risks:
                doc += f"║ ⚠️ {risk['risk'][:55]:<55} ║\n"
                doc += f"║   Mitigación: {risk['mitigation'][:50]:<50} ║\n"
                doc += f"║   Probabilidad: {risk['probability']} | Impacto: {risk['impact']}                       ║\n"
                doc += "║                                                                   ║\n"
        else:
            doc += "║ ✅ No se identificaron riesgos significativos                         ║\n"
        
        doc += f"""
╠══════════════════════════════════════════════════════════════════╣
║                        7. MÉTRICAS ESTIMADAS                     ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ ⏱️ Tiempo estimado: {metrics['estimated_weeks']} semanas ({metrics['estimated_days']} días)                     ║
║ 👥 Tamaño de equipo: {metrics['team_size']} desarrolladores                                     ║
║ 📊 Componentes totales: {metrics['total_components']}                                           ║
║ 📝 Líneas de código estimadas: {metrics['estimated_lines_of_code']}                                      ║
║ 🏗️ Deuda técnica estimada: {metrics['technical_debt_estimate']}                                      ║
║                                                                   ║
╚══════════════════════════════════════════════════════════════════╝
"""
        return doc
    
    def _plan_initial_sprints(self, components: List[Dict]) -> List[Dict]:
        """Planifica sprints iniciales"""
        sprints = []
        current_sprint = 1
        sprint_points = 0
        sprint_capacity = 10  # puntos por sprint (aprox)
        
        current_sprint_tasks = []
        
        # Ordenar por prioridad y dependencias
        high_priority = [c for c in components if c.get("priority") == "alta"]
        other = [c for c in components if c.get("priority") != "alta"]
        sorted_components = high_priority + other
        
        for comp in sorted_components:
            days = comp["estimated_days"]
            points = days
            
            if sprint_points + points > sprint_capacity and current_sprint_tasks:
                sprints.append({
                    "number": current_sprint,
                    "name": f"Sprint {current_sprint}",
                    "tasks": current_sprint_tasks,
                    "total_points": sprint_points,
                    "goal": self._generate_sprint_goal(current_sprint, current_sprint_tasks)
                })
                current_sprint += 1
                sprint_points = 0
                current_sprint_tasks = []
            
            current_sprint_tasks.append({
                "name": comp["name"],
                "description": comp["description"],
                "points": points,
                "priority": comp["priority"]
            })
            sprint_points += points
        
        if current_sprint_tasks:
            sprints.append({
                "number": current_sprint,
                "name": f"Sprint {current_sprint}",
                "tasks": current_sprint_tasks,
                "total_points": sprint_points,
                "goal": self._generate_sprint_goal(current_sprint, current_sprint_tasks)
            })
        
        return sprints
    
    def _generate_sprint_goal(self, sprint_num: int, tasks: List[Dict]) -> str:
        """Genera objetivo del sprint"""
        if sprint_num == 1:
            return "Establecer base del proyecto: configuración inicial y core"
        elif sprint_num == 2:
            return "Implementar funcionalidades principales y API base"
        else:
            return f"Completar {len(tasks)} componentes pendientes y pruebas"
    
    async def evaluate_technology_decision(self, context: str, options: List[str]) -> Dict:
        """
        Evalúa y recomienda entre opciones tecnológicas
        """
        print(f"🔍 {self.name}: Evaluando opciones tecnológicas...")
        
        evaluation = {
            "context": context,
            "options": [],
            "recommendation": None,
            "reasoning": [],
            "timestamp": datetime.now().isoformat()
        }
        
        for option in options:
            option_lower = option.lower()
            score = 0
            reasoning = []
            pros = []
            cons = []
            
            # Evaluar según contexto
            if "python" in context.lower():
                if "fastapi" in option_lower:
                    score += 8
                    reasoning.append("Excelente para APIs asíncronas y alto rendimiento")
                    pros.append("Async/await nativo")
                    pros.append("Documentación automática OpenAPI")
                    cons.append("Curva de aprendizaje para async")
                elif "django" in option_lower:
                    score += 7
                    reasoning.append("Full-featured, baterías incluidas")
                    pros.append("Admin panel automático")
                    pros.append("ORM potente")
                    cons.append("Más pesado y monolítico")
                elif "flask" in option_lower:
                    score += 6
                    reasoning.append("Ligero y flexible, microframework")
                    pros.append("Mínimo overhead")
                    pros.append("Gran ecosistema de extensiones")
                    cons.append("Requiere más configuración manual")
            
            if "base de datos" in context.lower() or "database" in context.lower():
                if "postgresql" in option_lower or "postgres" in option_lower:
                    score += 9
                    reasoning.append("Robusto, ACID completo, amplio soporte")
                    pros.append("JSONB para datos semiestructurados")
                    pros.append("Excelente concurrencia")
                    cons.append("Requiere más recursos")
                elif "mongodb" in option_lower:
                    score += 7
                    reasoning.append("Flexible, esquema dinámico, horizontal scalable")
                    pros.append("Alto rendimiento en escritura")
                    pros.append("Facilidad para prototipado")
                    cons.append("Consistencia eventual")
                elif "sqlite" in option_lower:
                    score += 5
                    reasoning.append("Ligero, sin servidor, ideal para desarrollo")
                    pros.append("Zero configuración")
                    pros.append("Portable")
                    cons.append("No para producción con carga alta")
            
            if "frontend" in context.lower():
                if "react" in option_lower:
                    score += 8
                    reasoning.append("Gran ecosistema, componentes reusables")
                    pros.append("Virtual DOM eficiente")
                    pros.append("React Native para mobile")
                    cons.append("Configuración inicial compleja")
                elif "vue" in option_lower:
                    score += 8
                    reasoning.append("Curva de aprendizaje suave, excelente documentación")
                    pros.append("Two-way binding")
                    pros.append("Single-file components")
                    cons.append("Menor ecosistema que React")
                elif "angular" in option_lower:
                    score += 7
                    reasoning.append("Framework completo, TypeScript nativo")
                    pros.append("Dependency injection")
                    pros.append("CLI potente")
                    cons.append("Mayor curva de aprendizaje")
            
            evaluation["options"].append({
                "name": option,
                "score": score,
                "score_percentage": score * 10,
                "reasoning": reasoning,
                "pros": pros[:3],
                "cons": cons[:3]
            })
        
        # Seleccionar mejor opción
        if evaluation["options"]:
            best = max(evaluation["options"], key=lambda x: x["score"])
            evaluation["recommendation"] = best["name"]
            evaluation["reasoning"] = best["reasoning"]
        
        # Registrar decisión
        self.decision_log.append({
            "timestamp": datetime.now().isoformat(),
            "context": context[:200],
            "options": options,
            "recommendation": evaluation["recommendation"]
        })
        
        return evaluation
    
    async def suggest_improvement(self, current_architecture: Dict) -> Dict:
        """
        Sugiere mejoras para una arquitectura existente
        """
        print(f"🔧 {self.name}: Analizando mejoras para arquitectura...")
        
        improvements = []
        
        # Analizar escala y recomendar mejoras
        scale = current_architecture.get("scale", "mediano")
        pattern = current_architecture.get("pattern", "")
        
        if scale == "pequeño" and "users" in current_architecture:
            improvements.append({
                "area": "escalabilidad",
                "suggestion": "Migrar a arquitectura por capas al superar 500 usuarios concurrentes",
                "impact": "medio",
                "effort": "medio"
            })
        
        if "Database" not in str(current_architecture.get("technology_stack", [])):
            improvements.append({
                "area": "persistencia",
                "suggestion": "Integrar capa de base de datos para persistencia de datos críticos",
                "impact": "alto",
                "effort": "medio"
            })
        
        if "testing" not in str(current_architecture.get("components", [])):
            improvements.append({
                "area": "calidad",
                "suggestion": "Implementar suite de pruebas unitarias y de integración",
                "impact": "alto",
                "effort": "bajo"
            })
        
        improvements.append({
            "area": "monitoreo",
            "suggestion": "Agregar sistema de monitoreo (Prometheus + Grafana) para observabilidad",
            "impact": "medio",
            "effort": "medio"
        })
        
        improvements.append({
            "area": "documentación",
            "suggestion": "Mantener documentación de API actualizada con OpenAPI/Swagger",
            "impact": "medio",
            "effort": "bajo"
        })
        
        result = {
            "current_scale": scale,
            "current_pattern": pattern,
            "suggestions": improvements[:5],
            "priority_order": ["calidad", "persistencia", "monitoreo", "documentación", "escalabilidad"],
            "timestamp": datetime.now().isoformat()
        }
        
        self.suggested_improvements.append(result)
        
        return result
    
    async def generate_diagram(self, architecture: Dict) -> str:
        """
        Genera representación textual de diagrama de arquitectura
        """
        pattern = architecture.get("pattern", "Monolítico")
        components = architecture.get("components", [])
        
        diagram = f"""
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DIAGRAMA DE ARQUITECTURA                             │
│                              ({pattern})                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         CLIENTES                                      │    │
│  │   (Web, Móvil, API)                                                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      API GATEWAY / LOAD BALANCER                      │    │
│  │                   (Rate limiting, Auth, Logging)                      │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                          CAPA DE SERVICIOS                            │    │
"""
        
        for i, comp in enumerate(components[:5]):
            diagram += f"│  │   ┌─ {comp.get('name', f'Componente {i+1}'):<50} ─┐   │    │\n"
        
        diagram += """│  └─────────────────────────────────────────────────────────────────────┘    │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         CAPA DE DATOS                                 │    │
│  │              (Base de datos, Caché, File Storage)                     │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                         FLUJO DE DATOS                                       │
│                                                                              │
│   1. Cliente → API Gateway   (Autenticación y validación)                   │
│   2. API Gateway → Servicio  (Enrutamiento a servicio correspondiente)      │
│   3. Servicio → Base de datos (Operaciones CRUD)                            │
│   4. Base de datos → Servicio (Resultados)                                  │
│   5. Servicio → Cliente      (Respuesta formateada)                         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
"""
        return diagram


# ============ WRAPPER PARA SISTEMA MULTIAGENTE ============

class ArchitectAgent(SoftwareArchitect):
    """Wrapper para usar como agente normal en el sistema multiagente"""
    
    def __init__(self):
        super().__init__(name="Architect")
        self.keywords = ["arquitectura", "diseño", "estructura", "tecnología", "stack", 
                        "patrón", "escalabilidad", "rendimiento", "decision", "tecnica",
                        "infraestructura", "componentes", "microservicios", "monolítico"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        # Detectar tipo de consulta
        if "diseña" in task_lower or "arquitectura" in task_lower or "diseño" in task_lower:
            # Extraer escala del mensaje
            scale = "mediano"
            if "pequeño" in task_lower or "pequeña" in task_lower or "simple" in task_lower:
                scale = "pequeño"
            elif "grande" in task_lower or "complejo" in task_lower or "escala" in task_lower:
                scale = "grande"
            
            result = await self.design_architecture(task, scale)
            
            # Formatear respuesta
            response = f"""🏗️ **Diseño de Arquitectura - {result['project_name']}**

## 📐 Visión General
- **Patrón seleccionado:** {result['pattern']}
- **Descripción:** {result['pattern_description']}
- **Escala:** {result['scale'].capitalize()}
- **Tiempo estimado:** {result['estimated_time_weeks']} semanas

## 🛠️ Stack Tecnológico
{chr(10).join([f"  • {tech}" for tech in result['technology_stack']])}

## 📦 Componentes Principales
{chr(10).join([f"  • **{c['name']}** ({c['estimated_days']} días) - {c['description'][:50]}" for c in result['components'][:5]])}

## ⚠️ Riesgos Identificados
{chr(10).join([f"  • {r['risk']}" for r in result['risks']]) if result['risks'] else "  • Ninguno significativo"}

## 📊 Métricas Estimadas
- Equipo: {result['metrics']['team_size']} desarrolladores
- Componentes: {result['metrics']['total_components']}
- Deuda técnica: {result['metrics']['technical_debt_estimate']}

## 📅 Sprints Iniciales
{chr(10).join([f"  **Sprint {s['number']}:** {', '.join([t['name'] for t in s['tasks']])} ({s['total_points']} pts)" for s in result['initial_sprints'][:3]])}

{result['documentation'][:800]}
"""
            return response
        
        elif "evalúa" in task_lower or "tecnología" in task_lower or "tecnologia" in task_lower or "stack" in task_lower:
            # Extraer opciones del mensaje
            options = re.findall(r'"([^"]+)"', task)
            if not options:
                # Buscar palabras clave comunes
                common_tech = ["fastapi", "django", "flask", "react", "vue", "angular", "postgresql", "mongodb", "sqlite"]
                options = [word for word in common_tech if word in task_lower]
            
            if len(options) < 2:
                # Proporcionar ayuda
                return """🔍 **Evaluación Tecnológica**

Para evaluar tecnologías, proporciona las opciones entre comillas.

**Ejemplo:** `evalúa "FastAPI" vs "Django" para API con muchas peticiones`

**Tecnologías disponibles:**
- Backend: FastAPI, Django, Flask, Node.js
- Frontend: React, Vue, Angular
- Bases de datos: PostgreSQL, MongoDB, SQLite, Redis
"""
            
            result = await self.evaluate_technology_decision(task, options)
            
            response = f"""🔍 **Evaluación Tecnológica**

**Contexto:** {result['context'][:150]}...

## 📊 Evaluación de Opciones
"""
            for opt in result['options']:
                response += f"""
### {opt['name']}
- **Puntuación:** {opt['score_percentage']}/100
- **✅ Pros:** {', '.join(opt['pros'][:2])}
- **❌ Contras:** {', '.join(opt['cons'][:2])}
"""
            
            response += f"""
## 🎯 Recomendación
**{result['recommendation']}** es la opción recomendada.
*Razón:* {', '.join(result['reasoning'][:2])}

_Esta evaluación se basa en el contexto proporcionado. Considera hacer pruebas de concepto para validar._
"""
            return response
        
        elif "mejora" in task_lower or "improve" in task_lower:
            # Sugerir mejoras
            current_arch = context.get("architecture", {}) if context else {}
            result = await self.suggest_improvement(current_arch)
            
            response = f"""🔧 **Sugerencias de Mejora Arquitectónica**

## 📋 Análisis Actual
- **Escala actual:** {result['current_scale'].capitalize()}
- **Patrón:** {result['current_pattern']}

## 💡 Mejoras Sugeridas
"""
            for impl in result['suggestions']:
                response += f"\n### {impl['area'].capitalize()}\n"
                response += f"- **Sugerencia:** {impl['suggestion']}\n"
                response += f"- **Impacto:** {impl['impact']} | **Esfuerzo:** {impl['effort']}\n"
            
            response += f"\n## 🎯 Prioridad de Implementación\n"
            for i, priority in enumerate(result['priority_order'][:3], 1):
                response += f"{i}. {priority.capitalize()}\n"
            
            return response
        
        elif "diagrama" in task_lower or "diagram" in task_lower:
            arch = context.get("architecture", {}) if context else {}
            if not arch:
                # Crear arquitectura de ejemplo
                arch = {
                    "pattern": "Arquitectura por Capas",
                    "scale": "mediano",
                    "components": [
                        {"name": "API Gateway"},
                        {"name": "Servicio de Usuarios"},
                        {"name": "Servicio de Productos"},
                        {"name": "Base de Datos"}
                    ]
                }
            
            diagram = await self.generate_diagram(arch)
            return f"📐 **Diagrama de Arquitectura**\n```\n{diagram}\n```"
        
        else:
            return f"""🏗️ **Agente Arquitecto de Software - {self.name}**

Soy el arquitecto senior con {self.experience_years} años de experiencia. Puedo ayudarte con:

## 📐 **Diseño de Arquitectura**
`Diseña arquitectura para un sistema de gestión de usuarios escala mediano`

## 🔧 **Evaluación Tecnológica**
`Evalúa "FastAPI" vs "Django" para API con muchas peticiones`

## 📁 **Estructura de Proyecto**
`Cómo estructurar un proyecto Python de tamaño mediano`

## ⚠️ **Análisis de Riesgos**
`Qué riesgos tiene usar microservicios para un equipo pequeño`

## 🔄 **Sugerencias de Mejora**
`Sugiere mejoras para mi arquitectura actual`

## 📊 **Diagrama**
`Genera diagrama de arquitectura`

## 📅 **Planificación**
`Planifica sprints para un sistema con autenticación y API`

## 🎯 **Decisiones Técnicas**
`Cuándo usar REST vs GraphQL`

**¿Qué necesitas diseñar hoy?**"""