# AgentTrabajadores/ceo_agent.py
"""
Agente CEO - Orquestador principal del sistema
INTEGRADO CON MÓDULOS AVANZADOS: PaperClip, Claude, AutoGPT
"""

import asyncio
import importlib
import inspect
import json
import random
import re
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

# ============ IMPORTS DE BASES EXISTENTES ============
from agency_agents.base_agent import BaseAgent
from bases.adaptive_memory import AdaptiveMemory
from bases.collaborative_memory import CollaborativeMemory
from bases.dynamic_rag_agent import DynamicRAGAgent
from bases.human_feedback_loop import HumanFeedbackLoop
from bases.multi_level_reflection import MultiLevelReflection, ReflectionLevel
from bases.self_adaptive_seal import SelfAdaptiveModel
from bases.continuous_personalization import PersonalizationManager
from bases.metrics_analyzer import MetricsAnalyzer
from agency_agents.zim_reader_agent import ZimReaderAgent
from bases.multi_tier_memory import MultiTierMemory
from agency_agents.memory_agent import MemoryAgent
from agency_agents.paz_secretary_agent import PazSecretaryAgent
from agency_agents.segi_agent import SegiAgent
from agency_agents.admi_agent import AdmiAgent

# ============ NUEVOS IMPORTS DE MÓDULOS AVANZADOS ============
try:
    from bases.document_quarantine import DocumentQuarantine, QuarantineStatus
    from bases.encryption_manager import EncryptionManager
    from bases.advanced_memory import AdvancedMemory, MemoryType, MemoryImportance
    from bases.enhanced_rag import EnhancedRAG
    from bases.professional_reports import ProfessionalReportGenerator, ReportType
    _HAS_ADVANCED = True
except ImportError as e:
    print(f"⚠️ Módulos avanzados no disponibles: {e}")
    _HAS_ADVANCED = False

# ============ NUEVOS AGENTES ============
try:
    from agency_agents.paperclip_style_agent import PaperClipStyleAgent
    from agency_agents.claude_style_agent import ClaudeStyleAgent
    from agency_agents.autonomous_researcher import AutonomousResearcher
    from agency_agents.reasoning_engine import ReasoningEngine
    from agency_agents.security_auditor_agent import SecurityAuditorAgent
    _HAS_ADVANCED_AGENTS = True
except ImportError as e:
    print(f"⚠️ Agentes avanzados no disponibles: {e}")
    _HAS_ADVANCED_AGENTS = False


class CEOAgent(BaseAgent):
    """
    Agente CEO - Orquestador principal con capacidades avanzadas
    Integra PaperClip, Claude, AutoGPT y mejores prácticas
    """
    
    def __init__(self):
        super().__init__(name="CEO", role="Director Ejecutivo y Orquestador Principal")
        self.keywords = ["ceo", "director", "orquestador", "coordinar", "empresa"]
        
        # ============ SISTEMAS DE MEJORA EXISTENTES ============
        self.adaptive_memory = AdaptiveMemory("CEO")
        self.collab_memory = CollaborativeMemory()
        self.dynamic_rag = DynamicRAGAgent()
        self.feedback_loop = HumanFeedbackLoop(self)
        self.reflection = MultiLevelReflection("CEO")
        self.seal_model = SelfAdaptiveModel("CEO_Strategy")
        self.personalization = PersonalizationManager()
        self.metrics = None
        
        # ============ NUEVOS SISTEMAS AVANZADOS ============
        if _HAS_ADVANCED:
            self.document_quarantine = DocumentQuarantine()
            self.encryption_manager = EncryptionManager()
            self.advanced_memory = AdvancedMemory("CEO")
            self.enhanced_rag = EnhancedRAG()
            self.report_generator = None
        else:
            self.document_quarantine = None
            self.encryption_manager = None
            self.advanced_memory = None
            self.enhanced_rag = None
            self.report_generator = None
        
        # ============ AGENTES SUBORDINADOS ============
        self.subordinates: Dict[str, BaseAgent] = {}
        
        # ============ MEMORIA CONVERSACIONAL ============
        self.conversation_history: List[Dict] = []
        self.user_contexts: Dict[str, Dict] = {}
        
        # ============ DESCUBRIR AGENTES EXISTENTES ============
        self._discover_existing_agents()
        
        # ============ INICIALIZAR NUEVOS AGENTES AVANZADOS ============
        if _HAS_ADVANCED_AGENTS:
            self._initialize_advanced_agents()
        
        # ============ REGISTRAR AL CEO MISMO ============
        self.subordinates["CEO"] = self
        
        print(f"\n📋 CEO inicializado con {len(self.subordinates)} agentes")
        if _HAS_ADVANCED:
            print(f"🔒 Módulos de seguridad activados")
            print(f"🧠 Memoria avanzada tipo PaperClip activada")
        if _HAS_ADVANCED_AGENTS:
            print(f"🤖 Agentes estilo Claude incorporados")

        # En el método __init__, después de inicializar otras memorias:
        # ============ MEMORIA MULTI-NIVEL ============
        self.multi_tier_memory = MultiTierMemory("CEO")

        # Iniciar consolidación automática
        self.multi_tier_memory.start_auto_consolidation(interval_seconds=300)
        print("🧠 Memoria Multi-Nivel con Heat Scoring activada")

        # Registrar el MemoryAgent
        try:
            memory_agent = MemoryAgent()
            self.subordinates["MemoryManager"] = memory_agent
            print("  ✅ MemoryAgent registrado")
        except Exception as e:
            print(f"  ⚠️ Error registrando MemoryAgent: {e}")
    
        # ============ AGENTE ZIM READER ============
        try:
            zim_reader = ZimReaderAgent()
            # Pasar referencia al CEO para notificaciones
            zim_reader.ceo = self
            self.subordinates["ZIMReader"] = zim_reader
            print("  ✅ ZIMReaderAgent registrado")
    
            # Iniciar escaneo
            zim_reader.start_scanner()
        except Exception as e:
            print(f"  ⚠️ Error inicializando ZIMReader: {e}")

        # En el método __init__, después de inicializar otros agentes
        try:
            paz = PazSecretaryAgent()
            self.subordinates["Paz"] = paz
            print("  ✅ PAZ - Secretaria Ejecutiva registrada")
        except Exception as e:
            print(f"  ⚠️ Error inicializando PAZ: {e}")

        # ============ AGENTES ADMI, SEGI, ARMYTAGE ============
        try:
            from agency_agents.admi_agent import AdmiAgent
            self.admi = AdmiAgent()
            self.subordinates["Admi"] = self.admi
            print("  ✅ AdmiAgent registrado")
        except Exception as e:
            print(f"  ⚠️ Error registrando Admi: {e}")
            self.admi = None

        try:
            from agency_agents.segi_agent import SegiAgent
            self.segi = SegiAgent(admi_agent=self.admi)
            self.subordinates["Segi"] = self.segi
            print("  ✅ SegiAgent registrado")
        except Exception as e:
            print(f"  ⚠️ Error registrando Segi: {e}")
            self.segi = None

        try:
            from agency_agents.armytage_agent import ArmytageAgent
            armytage = ArmytageAgent()
            self.subordinates["Armytage"] = armytage
            print("  ✅ ArmytageAgent registrado")
        except Exception as e:
            print(f"  ⚠️ Error registrando Armytage: {e}")

    def _discover_existing_agents(self):
        """Escanea y carga agentes existentes automáticamente"""
        agents_dir = Path(__file__).parent
        skip_files = ["__init__.py", "base_agent.py", "ceo_agent.py", "agent_room.py", 
                      "hyperactive_learner_agent.py", "natural_base_agent.py",
                      "paperclip_style_agent.py", "claude_style_agent.py",
                      "autonomous_researcher.py", "reasoning_engine.py", "security_auditor_agent.py"]
        
        for file_path in agents_dir.glob("*.py"):
            if file_path.name in skip_files:
                continue
            
            try:
                module_name = file_path.stem
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if hasattr(obj, '__bases__') and any('BaseAgent' in str(b) for b in obj.__bases__):
                        if obj != BaseAgent and obj != CEOAgent:
                            try:
                                instance = obj()
                                if instance.name not in self.subordinates:
                                    self.subordinates[instance.name] = instance
                                    print(f"  ✅ Detectado: {instance.name} ({instance.role})")
                            except Exception as e:
                                print(f"  ⚠️ Error instanciando {name}: {e}")
            except Exception as e:
                print(f"  ⚠️ Error cargando {file_path.name}: {e}")
    
    def _initialize_advanced_agents(self):
        """Inicializa los nuevos agentes de última generación"""
        
        try:
            paperclip = PaperClipStyleAgent()
            self.subordinates["PaperClip"] = paperclip
            print(f"  ✅ PaperClipStyleAgent: {paperclip.role}")
        except Exception as e:
            print(f"  ⚠️ Error inicializando PaperClip: {e}")
        
        try:
            claude = ClaudeStyleAgent()
            self.subordinates["Claude"] = claude
            print(f"  ✅ ClaudeStyleAgent: {claude.role}")
        except Exception as e:
            print(f"  ⚠️ Error inicializando Claude: {e}")
        
        try:
            researcher = AutonomousResearcher()
            self.subordinates["Researcher"] = researcher
            print(f"  ✅ AutonomousResearcher: {researcher.role}")
        except Exception as e:
            print(f"  ⚠️ Error inicializando Researcher: {e}")
        
        try:
            reasoning = ReasoningEngine()
            self.subordinates["ReasoningEngine"] = reasoning
            print(f"  ✅ ReasoningEngine: {reasoning.role}")
        except Exception as e:
            print(f"  ⚠️ Error inicializando ReasoningEngine: {e}")
        
        try:
            auditor = SecurityAuditorAgent()
            self.subordinates["SecurityAuditor"] = auditor
            auditor.start_monitoring()
            print(f"  ✅ SecurityAuditor: {auditor.role}")
        except Exception as e:
            print(f"  ⚠️ Error inicializando SecurityAuditor: {e}")
    
    # ============ MÉTODOS DE SEGURIDAD ============
    
    async def scan_document_security(self, file_path: Path) -> Dict[str, Any]:
        """Escanea un documento en busca de amenazas"""
        if not self.document_quarantine:
            return {"safe": True, "message": "Módulo de cuarentena no disponible"}
        
        is_safe, reason, report = self.document_quarantine.scan_document(file_path)
        
        if not is_safe:
            file_id = self.document_quarantine.quarantine_file(file_path, reason, report)
            return {
                "safe": False,
                "quarantined": True,
                "file_id": file_id,
                "reason": reason,
                "report": report
            }
        
        return {"safe": True, "quarantined": False, "report": report}
    
    def encrypt_sensitive_data(self, data: str, context: str = "user_data") -> str:
        """Encripta datos sensibles"""
        if self.encryption_manager:
            return self.encryption_manager.encrypt_data(data, context)
        return data
    
    def decrypt_sensitive_data(self, encrypted_data: str, context: str = "user_data") -> str:
        """Desencripta datos sensibles"""
        if self.encryption_manager:
            return self.encryption_manager.decrypt_data(encrypted_data, context)
        return encrypted_data
    
    # ============ MÉTODOS DE MEMORIA AVANZADA ============
    
    async def remember_important_fact(self, fact: str, importance: str = "high", tags: List[str] = None):
        """Almacena un hecho importante en memoria avanzada"""
        if not self.advanced_memory:
            return None
        
        importance_map = {
            "trivial": MemoryImportance.TRIVIAL,
            "low": MemoryImportance.LOW,
            "medium": MemoryImportance.MEDIUM,
            "high": MemoryImportance.HIGH,
            "critical": MemoryImportance.CRITICAL
        }
        
        mem_importance = importance_map.get(importance, MemoryImportance.MEDIUM)
        
        memory_id = self.advanced_memory.remember(
            content=fact,
            memory_type=MemoryType.SEMANTIC,
            importance=mem_importance,
            tags=tags or ["important"]
        )
        
        return memory_id
    
    async def recall_knowledge(self, query: str, limit: int = 5) -> List:
        """Recupera conocimiento relevante de memoria avanzada"""
        if not self.advanced_memory:
            return []
        return self.advanced_memory.recall(query, limit=limit)
    
    # ============ MÉTODOS DE RAG MEJORADO ============
    
    async def query_with_validation(self, query: str) -> Dict[str, Any]:
        """Realiza una consulta RAG con validación cruzada"""
        if not self.enhanced_rag:
            return {"query": query, "sources": [], "contradictions": [], "response": "Módulo RAG no disponible"}
        
        return await self.enhanced_rag.retrieve_with_validation(query)
    
    # ============ MÉTODOS DE REPORTES ============
    
    async def generate_professional_report(self, report_type: str, period_days: int = 7) -> Dict:
        """Genera reporte profesional"""
        if not self.report_generator and _HAS_ADVANCED:
            auditor = self.subordinates.get("SecurityAuditor")
            self.report_generator = ProfessionalReportGenerator(self, auditor)
        
        if not self.report_generator:
            return {"error": "Generador de reportes no disponible"}
        
        type_map = {
            "executive": ReportType.EXECUTIVE,
            "security": ReportType.SECURITY,
            "performance": ReportType.PERFORMANCE,
            "knowledge": ReportType.KNOWLEDGE,
            "technical": ReportType.TECHNICAL,
            "audit": ReportType.AUDIT
        }
        
        report_type_enum = type_map.get(report_type, ReportType.EXECUTIVE)
        
        return await self.report_generator.generate_report(
            report_type=report_type_enum,
            period_days=period_days,
            output_format="markdown"
        )
    
    # ============ SELECCIÓN DE AGENTES RELEVANTES ============
    
    async def _select_relevant_agents(self, message: str, strategy: Dict) -> List[str]:
        """Selecciona agentes relevantes para el mensaje"""
        selected = []
        message_lower = message.lower()
        
        # Mapeo de palabras clave a agentes
        keyword_agent_map = {
            "seguridad": ["SecurityAuditor"],
            "auditor": ["SecurityAuditor"],
            "reporte": ["SecurityAuditor"],
            "investigar": ["Researcher"],
            "analizar": ["Claude", "ReasoningEngine"],
            "razonar": ["ReasoningEngine", "Claude"],
            "memoria": ["PaperClip"],
            "recordar": ["PaperClip"],
            "guardar": ["PaperClip"],
            "claude": ["Claude"],
            "paperclip": ["PaperClip"],
            "investigación": ["Researcher"],
            "código": ["PythonDev", "CodeReviewer"],
            "programar": ["PythonDev"],
            "test": ["Tester"],
            "arquitectura": ["Architect"],
            "documentación": ["DocWriter"],
            "despliegue": ["DevOps"],
            "café": ["Ania"],
            "anime": ["Ania"],
            "economía": ["Isabel Montero", "Alejandro Fuentes"],
            "ley": ["Roberto Carballo", "Yamila Pérez"],
        }
        
        for keyword, agents in keyword_agent_map.items():
            if keyword in message_lower:
                selected.extend(agents)
        
        # También buscar por keywords de cada agente
        for agent_name, agent in self.subordinates.items():
            if agent_name == "CEO":
                continue
            keywords = getattr(agent, "keywords", [])
            if any(kw in message_lower for kw in keywords):
                if agent_name not in selected:
                    selected.append(agent_name)
        
        # Si hay @mentions específicas
        mention_match = re.search(r'@(\w+)', message)
        if mention_match:
            mentioned = mention_match.group(1)
            for agent_name in self.subordinates.keys():
                if mentioned.lower() in agent_name.lower():
                    if agent_name not in selected:
                        selected.append(agent_name)
        
        if not selected:
            selected = ["CEO"]
        
        return list(set(selected))[:5]
    
    # ============ PROCESAMIENTO PRINCIPAL ============
    
    async def process_message(self, message: str, user_id: str = "default") -> Dict[str, Any]:
        # VALIDACIÓN: evitar que message sea None o no string
        if message is None or not isinstance(message, str):
            return {
                "response": "⚠️ No se recibió un mensaje válido. Por favor, escribe algo.",
                "used_agents": [],
                "timestamp": datetime.now().isoformat(),
                "error": "empty_message"
            }
    
        # Limpiar espacios y asegurar que no esté vacío
        message = message.strip()
        if not message:
            return {
                "response": "⚠️ El mensaje no puede estar vacío.",
                "used_agents": [],
                "timestamp": datetime.now().isoformat(),
                "error": "empty_message"
            }

        start_time = datetime.now()
        
        # ============ 1. ANÁLISIS DE SEGURIDAD ============
        auditor = self.subordinates.get("SecurityAuditor")
        if auditor and message:  # Asegurar que message no sea None
            is_threat, event = auditor.analyze_request(
                user_id=None,
                username=user_id,
                request_data=message,  # message ya es string no vacío
                ip_address="local"
            )
            
            if is_threat:
                return {
                    "response": "⚠️ Tu consulta ha sido marcada para revisión de seguridad. Por favor, reformula tu pregunta.",
                    "used_agents": ["SecurityAuditor"],
                    "security_blocked": True,
                    "timestamp": datetime.now().isoformat()
                }
        
        # ============ 2. MEMORIA AVANZADA ============
        relevant_memories = []
        if self.advanced_memory:
            relevant_memories = self.advanced_memory.recall(message, limit=3)
        
        # ============ 3. RAG MEJORADO ============
        rag_result = None
        if self.enhanced_rag:
            rag_result = await self.enhanced_rag.retrieve_with_validation(message)
        
        # ============ 4. SELECCIÓN DE AGENTES ============
        strategy = {"primary_action": "multi_agent"}
        relevant_agents = await self._select_relevant_agents(message, strategy)
        
        # ============ 5. EJECUTAR AGENTES SELECCIONADOS ============
        responses = []
        for agent_name in relevant_agents:
            agent = self.subordinates.get(agent_name)
            if agent and agent_name != "CEO":
                try:
                    response = await agent.process_task(message, {"user_id": user_id})
                    responses.append({
                        "agent": agent_name,
                        "response": response,
                        "role": getattr(agent, "role", "Agente")
                    })
                except Exception as e:
                    responses.append({
                        "agent": agent_name,
                        "response": f"[Error] {str(e)}",
                        "error": True
                    })
        
        # ============ 6. GENERAR RESPUESTA CONSOLIDADA ============
        if responses:
            final_response = self._consolidate_responses(responses, rag_result, relevant_memories)
        else:
            if rag_result and rag_result.get("sources"):
                final_response = self._generate_rag_response(rag_result)
            else:
                final_response = self._generate_fallback_response(message, relevant_memories)
        
        # ============ 7. APRENDIZAJE POST-INTERACCIÓN ============
        if self.advanced_memory:
            self.advanced_memory.remember(
                content=f"Usuario preguntó: {message[:200]}\nCEO respondió: {final_response[:200]}",
                memory_type=MemoryType.EPISODIC,
                importance=MemoryImportance.MEDIUM,
                tags=["interaction", user_id]
            )
        
        if self.metrics:
            duration = (datetime.now() - start_time).total_seconds()
            self.metrics.record_interaction("CEO", True, duration, user_id)
        
        # Dentro de process_message, antes de return, añade:
        individual = []
        for r in responses:
            individual.append({
                "agent": r["agent"],
                "response": r["response"],
                "role": r.get("role", "Agente")
            })

        return {
            "response": final_response,
            "used_agents": relevant_agents,
            "individual_responses": individual,
            "responses_details": responses,
            "rag_confidence": rag_result.get("overall_confidence", 0) if rag_result else 0,
            "relevant_memories": len(relevant_memories),
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id
        }

        # ============ 8. APRENDIZAJE POST-INTERACCIÓN ============
        msg_lower = message.lower()
        es_root = (user_id == "root")  # Identificar si es root

        # Delegar a Segi si el mensaje es de seguridad y Segi existe
        if "seguridad" in msg_lower or "auditar" in msg_lower or "revisar" in msg_lower or "plan" in msg_lower:
            if hasattr(self, 'segi') and self.segi:
                return await self.segi.process_message(message, user_id)
            else:
                return "🔒 Agente Segi no disponible para consultas de seguridad."

        # Delegar a Admi si es un comando directo de administración y Admi existe
        elif "ejecutar orden" in msg_lower or "explorar red" in msg_lower:
            if hasattr(self, 'admi') and self.admi:
                return await self.admi.process_message(message, user_id)
            else:
                return "🖧 Agente Admi no disponible para comandos de administración."

    def _consolidate_responses(self, responses: List[Dict], rag_result: Dict, memories: List) -> str:
        """Consolida respuestas de múltiples agentes"""
        if len(responses) == 1:
            return responses[0]["response"]
        
        consolidated = "🧠 **Análisis del Equipo Multi-Agente**\n\n"
        
        for resp in responses[:3]:
            if not resp.get("error"):
                consolidated += f"**{resp['agent']}** ({resp['role']}):\n{resp['response'][:400]}\n\n"
        
        if rag_result and rag_result.get("sources"):
            consolidated += f"\n📚 **Fuentes consultadas:** {len(rag_result['sources'])} documentos\n"
            consolidated += f"🔍 **Confianza:** {rag_result.get('overall_confidence', 0)*100:.0f}%\n"
        
        return consolidated
    
    def _generate_rag_response(self, rag_result: Dict) -> str:
        """Genera respuesta basada en RAG validado"""
        response = f"📚 **Información encontrada:**\n\n"
        
        for source in rag_result.get("sources", [])[:2]:
            src = source.get("source", {})
            response += f"**{src.get('file_name', 'Documento')}**\n"
            response += f"{src.get('excerpt', '')[:300]}...\n"
            response += f"🏷️ Confianza: {source.get('confidence', 0)*100:.0f}%\n\n"
        
        if rag_result.get("contradictions"):
            response += f"\n⚠️ **Nota:** Se detectaron perspectivas diferentes en las fuentes.\n"
        
        return response
    
    def _generate_fallback_response(self, message: str, memories: List) -> str:
        """Genera respuesta cuando no hay RAG"""
        if memories:
            return f"🧠 Recordando información relevante: {memories[0].content[:300]}..."
        
        return f"🔍 No encontré información específica sobre '{message[:100]}' en los documentos disponibles. ¿Podrías subir documentos relacionados a la carpeta 'documentos'?"
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Implementación requerida por BaseAgent"""
        result = await self.process_message(task, (context or {}).get("user_id", "default"))
        return result["response"]
    
    def get_agents_info(self) -> Dict[str, str]:
        """Retorna información de todos los agentes"""
        return {name: agent.role for name, agent in self.subordinates.items()}