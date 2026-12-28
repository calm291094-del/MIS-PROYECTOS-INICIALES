#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import json
import random
import threading
import time
import pygame
import traceback
import logging
import schedule
import tkinter as tk
from datetime import datetime, timedelta
from PIL import Image, ImageDraw
from tkinter import ttk, messagebox, Menu, scrolledtext, filedialog
from pathlib import Path

# Detectar modo portable
IS_PORTABLE = getattr(sys, 'frozen', False)

# ========== IMPORTACIONES CRÍTICAS (deben existir) ==========
try:
    from bases.avatar_gui import AvatarWindow
    from bases.task_manager import TaskManager
    from bases.startup_manager import StartupManager
    from bases.video_manager import VideoManager
    from bases.level_system import LevelSystem
    from bases.diary_system import DiarySystem
    from bases.chat_system import ChatSystem
    from bases.chat_window import ChatWindow
    from bases.mission_system import MissionSystem
    from bases.agent_orchestrator import AgentOrchestrator
    from bases.agents import (
        AgenteJSON, AgenteModelo,
        CoffeeAgent, AnimeAgent, ZombieAgent,
        EmotionalAgent, PlannerAgent,
        AgenteDocumentos
    )
except ImportError as e:
    print(f"❌ Error crítico importando módulos esenciales: {e}")
    print("La aplicación no puede continuar sin estos módulos.")
    sys.exit(1)

# ========== IMPORTACIONES OPCIONALES ==========
try:
    from bases.agent_charlie.voice_assistant import VoiceAssistant
    VOICE_ASSISTANT_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Agente Charlie no disponible (opcional): {e}")
    VoiceAssistant = None
    VOICE_ASSISTANT_AVAILABLE = False


class DesktopAssistant:
    def __init__(self):
        # Configuración básica
        self.app_name = "Asistente Ania"
        self.version = "6.0"
        self.running = True

        # ==================== CONFIGURACIÓN PORTABLE ====================
        if IS_PORTABLE and hasattr(sys, '_MEIPASS'):
            self.app_dir = Path(sys.executable).parent
            self.meipass_dir = Path(sys._MEIPASS)
            self.data_dir = self.app_dir / "data"
            self.assets_dir = self.data_dir / "assets"
            self.bases_dir = self.data_dir / "bases"
            self.json_dir = self.data_dir / "json"
            if not self.assets_dir.exists():
                self.assets_dir = self.meipass_dir / "assets"
            if not self.bases_dir.exists():
                self.bases_dir = self.meipass_dir / "bases"
            if not self.json_dir.exists():
                self.json_dir = self.meipass_dir / "json"
        else:
            self.app_dir = Path(os.path.dirname(os.path.abspath(__file__)))
            self.data_dir = self.app_dir / "data"
            self.assets_dir = self.app_dir / "assets"
            self.bases_dir = self.app_dir / "bases"
            self.json_dir = self.app_dir / "json"

        self.data_dir.mkdir(exist_ok=True)
        self.assets_dir.mkdir(exist_ok=True)
        self.bases_dir.mkdir(exist_ok=True)
        self.json_dir.mkdir(exist_ok=True)

        # Archivos de configuración
        self.config_file = self.data_dir / "config.json"
        self.tasks_file = self.data_dir / "tasks.json"
        self.mensajes_file = self.json_dir / "mensajes_programados.json"
        self.chat_json_path = self.data_dir / "chat_intenciones.json"

        self.notification_sound = None
        self.sound_file = self.assets_dir / "pss.mp3"

        # Cargar configuración y mensajes
        self.config = self.load_config()
        self.mensajes_programados = self.cargar_mensajes_programados()

        # Configurar logging centralizado
        from bases.logger_config import setup_logging
        setup_logging(str(self.data_dir))
        self.logger = logging.getLogger("DesktopAssistant")
        self.logger.info("=" * 60)
        self.logger.info("INICIANDO ASISTENTE ANIA")
        self.logger.info("=" * 60)

        # Inicializar sonido
        self.initialize_audio()

        # ==================== NUEVO: CONTEXTO Y BUS DE EVENTOS ====================
        from bases.app_context import AppContext
        from bases.event_bus import EventBus
        self.ctx = AppContext()
        self.ctx.data_dir = self.data_dir
        self.ctx.config = self.config
        self.ctx.event_bus = EventBus()

        # ==================== INICIALIZAR SISTEMAS ====================
        self.logger.info("✨ Inicializando sistema de evolución...")
        try:
            self.level_system = LevelSystem(str(self.data_dir))
            self.ctx.register('level_system', self.level_system)

            self.diary_system = DiarySystem(str(self.data_dir))
            self.ctx.register('diary_system', self.diary_system)

            if hasattr(self.level_system, 'diary_system'):
                self.level_system.diary_system = self.diary_system
            if hasattr(self.diary_system, 'level_system'):
                self.diary_system.level_system = self.level_system

            self.validate_system_data()
        except Exception as e:
            self.logger.warning(f"⚠️ Error inicializando sistemas: {e}")
            self.create_default_systems()
            # Asegurar que los sistemas por defecto también estén en el contexto
            if hasattr(self, 'level_system'):
                self.ctx.register('level_system', self.level_system)
            if hasattr(self, 'diary_system'):
                self.ctx.register('diary_system', self.diary_system)

        # ==================== SISTEMA DE INTELIGENCIA EMOCIONAL ====================
        self.logger.info("🧠 Inicializando sistema de inteligencia emocional...")
        try:
            from bases.emotional_intelligence import EmotionalIntelligence
            self.emotional_intelligence = EmotionalIntelligence(str(self.data_dir))
            self.ctx.register('emotional_intelligence', self.emotional_intelligence)
            self.logger.info("✅ Sistema emocional inicializado")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando inteligencia emocional: {e}")
            self.emotional_intelligence = None

        # ==================== INICIALIZAR ORQUESTADOR DE AGENTES ====================

        # ==================== ORQUESTADOR DE AGENTES ====================
        self.logger.info("=" * 60)
        self.logger.info("🤖 INICIALIZANDO SISTEMA DE AGENTES")
        self.logger.info("=" * 60)

        from bases.agent_orchestrator import AgentOrchestrator
        from bases.agents import (
            AgenteJSON, AgenteModelo,
            CoffeeAgent, AnimeAgent, ZombieAgent,
            EmotionalAgent, PlannerAgent,
            AgenteDocumentos
        )

        self.agent_orchestrator = AgentOrchestrator(
            data_dir=str(self.data_dir),
            config_dir="config"
        )
        self.ctx.register('agent_orchestrator', self.agent_orchestrator)

        # Registrar agentes (ejemplo, ajusta según tus agentes)
        try:
            agente_json = AgenteJSON(ruta_json="json/chat_intenciones.json")
            self.agent_orchestrator.register_agent(
                agente_json, name="JSON Agent", priority=3,
                agent_type="json", enabled_by_default=True
            )
            self.logger.info("✅ Agente JSON registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente JSON: {e}")

        try:
            agente_modelo = AgenteModelo(carpeta_modelo="modelo")
            self.agent_orchestrator.register_agent(
                agente_modelo, name="Model Agent", priority=2,
                agent_type="model", enabled_by_default=False
            )
            self.logger.info("✅ Agente Modelo registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Modelo: {e}")

        try:
            agente_cafe = CoffeeAgent(self.data_dir)
            self.agent_orchestrator.register_agent(
                agente_cafe, name="Coffee Agent", priority=2,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Café registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Café: {e}")

        try:
            agente_anime = AnimeAgent(self.data_dir)
            self.agent_orchestrator.register_agent(
                agente_anime, name="Anime Agent", priority=2,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Anime registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Anime: {e}")

        try:
            agente_zombie = ZombieAgent(self.data_dir)
            self.agent_orchestrator.register_agent(
                agente_zombie, name="Zombie Agent", priority=2,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Zombie registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Zombie: {e}")

        try:
            agente_emocional = EmotionalAgent(self.data_dir)
            self.agent_orchestrator.register_agent(
                agente_emocional, name="Emotional Agent", priority=3,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Emocional registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Emocional: {e}")

        try:
            agente_planificador = PlannerAgent(self.data_dir)
            self.agent_orchestrator.register_agent(
                agente_planificador, name="Planner Agent", priority=2,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Planificador registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Planificador: {e}")

        try:
            agente_documentos = AgenteDocumentos(carpeta_documentos="Documentos-Agente")
            self.agent_orchestrator.register_agent(
                agente_documentos, name="Document Agent", priority=2,
                agent_type="specialized", enabled_by_default=True
            )
            self.logger.info("✅ Agente Documentos registrado")
        except Exception as e:
            self.logger.error(f"⚠️ Error registrando Agente Documentos: {e}")

        # ==================== SISTEMA DE MISIONES ====================
        self.logger.info("✨ Inicializando sistema de misiones y estados de ánimo...")
        try:
            from bases.mission_system import MissionSystem
            self.mission_system = MissionSystem(str(self.data_dir))
            self.ctx.register('mission_system', self.mission_system)

            if hasattr(self, 'level_system'):
                self.mission_system.level_system = self.level_system
                self.level_system.mission_system = self.mission_system

            self.mission_system.start_mood_monitoring()
            self.mission_system.start_event_checker()
            self.apply_mood_effects()
            self.logger.info("✅ Sistema de misiones inicializado correctamente")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando sistema de misiones: {e}")
            self.mission_system = None

        # ==================== PROCESADOR NLP ====================
        self.logger.info("🧠 Inicializando procesador NLP...")
        try:
            from bases.nlp_processor import NLPProcessor
            self.nlp_processor = NLPProcessor(str(self.data_dir))
            self.ctx.register('nlp_processor', self.nlp_processor)
            self.logger.info("✅ Procesador NLP inicializado")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando NLP: {e}")
            self.nlp_processor = None

        # ==================== PERSISTENCIA EMOCIONAL ====================
        self.logger.info("💾 Inicializando persistencia emocional...")
        try:
            from bases.emotional_persistence import EmotionalPersistence
            self.emotional_persistence = EmotionalPersistence(str(self.data_dir))
            self.ctx.register('emotional_persistence', self.emotional_persistence)
            self.logger.info("✅ Persistencia emocional inicializada")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando persistencia emocional: {e}")
            self.emotional_persistence = None

        # ==================== APRENDIZAJE POR REFUERZO ====================
        self.logger.info("🎯 Inicializando sistema de aprendizaje...")
        try:
            from bases.reinforcement_learning import ReinforcementLearning
            self.reinforcement_learning = ReinforcementLearning(str(self.data_dir))
            self.ctx.register('reinforcement_learning', self.reinforcement_learning)
            self.logger.info("✅ Sistema de aprendizaje inicializado")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando aprendizaje: {e}")
            self.reinforcement_learning = None

        # ==================== GESTOR DE TAREAS ====================
        self.task_manager = TaskManager(self.tasks_file)
        self.ctx.register('task_manager', self.task_manager)

        # ==================== STARTUP MANAGER ====================
        self.startup_manager = StartupManager(self.app_name, str(self.app_dir / "main.py"))

        # ==================== SISTEMA DE CHAT ====================
        self.logger.info("💬 Inicializando sistema de chat...")
        try:
            from bases.chat_system import ChatSystem
            orchestrator = getattr(self, 'agent_orchestrator', None)
            emotional_intel = getattr(self, 'emotional_intelligence', None)
            self.chat_system = ChatSystem(
                json_path=str(self.chat_json_path),
                orchestrator=orchestrator,
                emotional_intelligence=emotional_intel
            )
            self.ctx.register('chat_system', self.chat_system)
            self.logger.info("✅ Sistema de chat inicializado correctamente")
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando chat system: {e}")
            self.chat_system = None

        # ==================== VIDEO MANAGER ====================
        self.video_manager = VideoManager()
        self.video_manager.video_dir = self.assets_dir
        self.ctx.register('video_manager', self.video_manager)

        # --- VISUALIZADOR DE AGENTES (se inicializará después con self.root) ---
        self.agent_visualizer = None

        # ==================== FIN SISTEMAS AVANZADOS ====================

        # Actualizar versión según nivel
        self.update_version_based_on_level()

        # Estado del avatar
        self.avatar_window = None

        self.chat_window = None

        # Variables para control de mensajes temporales
        self.ultimo_mensaje_temporal = None
        self.contador_intervalos = {
            "agua": datetime.now(),
            "descanso": datetime.now(),
            "postura": datetime.now()
        }

        # Control de intervalos para videos
        self.last_video_time = datetime.now()

        # Crear ventana Tkinter principal (oculta)
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(f"{self.app_name} v{self.version}")

        # ========== AGENTE CHARLIE (MODO TEXTO) ==========
        print("🤖 Inicializando agente Charlie (modo texto sin micrófono)...")
        try:
            from bases.agent_charlie.voice_assistant import VoiceAssistant
    
            # Inicializar Charlie en modo texto (no requiere micrófono)
            self.charlie_assistant = VoiceAssistant(
                use_text_mode=True,      # Usar modo texto en lugar de voz
                parent_window=self.root   # Ventana padre para el diálogo
            )
            self.charlie_assistant.start()
            self.logger.info("✅ Agente Charlie inicializado (modo texto)")
            print("✅ Charlie está listo - Escribe 'charlie' en el chat para abrir la consola de comandos")
    
        except Exception as e:
            self.logger.error(f"⚠️ Error inicializando Charlie: {e}")
            self.charlie_assistant = None
            print("⚠️ No se pudo inicializar Charlie, continuando sin él")
        # ========== FIN CHARLIE ==========

        # Diccionario para rastrear ventanas abiertas
        self.open_windows = {}

        # Crear ventana del avatar
        self.create_avatar_window()

        # Asignar avatar al gestor de videos
        if self.avatar_window:
            self.video_manager.avatar_window = self.avatar_window

        # --- Configurar el visualizador de agentes AHORA que existe self.root ---
        if hasattr(self, 'agent_visualizer') and self.agent_visualizer is None:
            self.logger.info("🎨 Configurando visualizador de agentes con la ventana principal...")
            try:
                from bases.agent_visualizer import AgentVisualizer
                self.agent_visualizer = AgentVisualizer(self.root, self.agent_orchestrator)
                self.logger.info("✅ Visualizador de agentes configurado")
            except Exception as e:
                self.logger.error(f"⚠️ Error configurando visualizador: {e}")
                self.agent_visualizer = None

        # Mostrar mensaje inicial personalizado por nivel
        self.mostrar_mensaje_bienvenida_nivel()

        # Registrar inicio en el diario
        self.register_startup_event()

        # Verificar y aplicar recompensas diarias
        self.check_daily_rewards()

        self.logger.info("✅ Sistema portable inicializado correctamente")

    # ==================== MÉTODOS DE LA CLASE (a partir de aquí) ====================

    # ==================== MÉTODOS NUEVOS PARA SISTEMA DE MISIONES ====================
    
    def apply_mood_effects(self):
        """Aplicar efectos del estado de ánimo actual - VERSIÓN CORREGIDA"""
        if not self.mission_system:
            return

        try:
            # Obtener información del estado de ánimo
            mood_info = self.mission_system.get_mood_display_info()
            
            # Obtener efectos (ahora usando el nuevo método)
            effects = self.mission_system.get_mood_effects()

            self.logger.info(f"🎭 Aplicando efectos de ánimo: {mood_info.get('state')} {mood_info.get('emoji')}")
            self.logger.info(f"   Efectos: {effects}")

            # Ajustar configuración basada en efectos
            if "message_frequency" in effects:
                # Ajustar intervalo de mensajes
                base_interval = self.config.get("intervalo_mensajes", 30)
                adjusted_interval = int(base_interval * effects["message_frequency"])
                self.config["intervalo_mensajes"] = max(5, min(adjusted_interval, 120))
                self.logger.info(f"   Intervalo mensajes ajustado: {self.config['intervalo_mensajes']} min")

            if "video_probability" in effects:
                # Ajustar probabilidad de videos
                base_video_setting = self.config.get("videos_activos", True)
                if effects["video_probability"] < 0.2:
                    self.config["videos_activos"] = False
                    self.logger.info("   Videos desactivados por estado de ánimo")
                else:
                    self.config["videos_activos"] = base_video_setting

        except Exception as e:
            self.logger.error(f"⚠️ Error aplicando efectos de estado de ánimo: {e}")
            traceback.print_exc()
    
    def mostrar_mensaje_con_estado(self, mensaje, duration=5000):
        """Mostrar mensaje considerando el estado de ánimo actual"""
        if not self.mission_system:
            self.show_message(mensaje, duration)
            return
        
        try:
            mood_info = self.mission_system.get_mood_display_info()
            mood_msg = self.mission_system.get_mood_message("greeting")
            
            # Combinar mensaje con estado de ánimo
            full_message = f"{mood_msg}\n\n{mensaje}"
            
            # Mostrar con colores si es posible
            self.show_message(full_message, duration)
            
        except Exception as e:
            self.logger.error(f"⚠️ Error mostrando mensaje con estado: {e}")
            self.show_message(mensaje, duration)
    
    def verificar_misiones(self, tipo, objetivo, valor=1):
        """Verificar progreso en misiones"""
        if not self.mission_system:
            return []
        
        try:
            misiones_completadas = self.mission_system.check_mission_completion(tipo, objetivo, valor)
            
            for mision in misiones_completadas:
                # Dar recompensa
                recompensa = mision.get("reward", {})
                xp = recompensa.get("xp", 0)
                monedas = recompensa.get("coins", 0)
                titulo = recompensa.get("title", "")
                badge = recompensa.get("badge", "")
                outfit = recompensa.get("outfit", "")
                habilidad = recompensa.get("ability", "")
                
                if xp > 0:
                    self.gain_experience(xp, "mission", f"Misión completada: {mision.get('name', '')}")
                
                # Mostrar notificación
                mensaje_recompensa = f"🏆 ¡Misión completada!\n{mision.get('name', '')}\n\n"
                if xp > 0:
                    mensaje_recompensa += f"✨ +{xp} XP\n"
                if monedas > 0:
                    mensaje_recompensa += f"🪙 +{monedas} monedas\n"
                if titulo:
                    mensaje_recompensa += f"👑 {titulo}\n"
                
                self.show_message(mensaje_recompensa, 6000)
                self.play_notification_sound()
                
                # Registrar en diario
                if hasattr(self.diary_system, 'add_diary_entry'):
                    self.diary_system.add_diary_entry(
                        content=f"Misión completada: {mision.get('name', '')} - {mision.get('description', '')}",
                        category="achievement",
                        mood="accomplished",
                        tags=["mission_completed", mision.get("id", ""), *mision.get("tags", [])]
                    )
            
            return misiones_completadas
            
        except Exception as e:
            self.logger.error(f"⚠️ Error verificando misiones: {e}")
            return []
    
    # ==================== FIN MÉTODOS NUEVOS ====================
    
    def _find_chat_json(self):
        """Buscar archivo chat_intenciones.json en múltiples ubicaciones"""
        possible_paths = [
            self.data_dir / "chat_intenciones.json",  # PRIMERO en data_dir
            self.json_dir / "chat_intenciones.json",
            self.bases_dir / "chat_intenciones.json",
            self.assets_dir / "chat_intenciones.json",
            self.app_dir / "chat_intenciones.json",
        ]
        
        for path in possible_paths:
            if path.exists():
                pself.logger.info(f"✅ Encontrado chat_intenciones.json en: {path}")
                return path
        
        self.logger.error("⚠️ No se encontró chat_intenciones.json, se creará uno nuevo")
        return self.data_dir / "chat_intenciones.json"  # Crear en data_dir
    
    def inicializar_chat_system(self):
        """Inicializar el sistema de chat con manejo robusto de errores"""
        try:
            self.logger.info(f"📂 Intentando cargar chat desde: {self.chat_json_path}")
            
            if self.chat_json_path.exists():
                file_size = self.chat_json_path.stat().st_size
                if file_size == 0:
                    self.logger.warning("⚠️ Archivo de chat vacío, creando datos por defecto...")
                    self.chat_system = ChatSystem(str(self.chat_json_path))
                    self.logger.info("✅ Sistema de chat básico creado")
                else:
                    with open(self.chat_json_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if not content.strip():
                            self.logger.warning("⚠️ Archivo de chat vacío, creando datos por defecto...")
                            self.chat_system = ChatSystem(str(self.chat_json_path))
                        else:
                            try:
                                data = json.loads(content)
                                self.chat_system = ChatSystem(str(self.chat_json_path))
                                entrenamiento_count = len(data.get('entrenamiento', []))
                                self.logger.info(f"✅ Sistema de chat cargado correctamente con {entrenamiento_count} intenciones")
                            except json.JSONDecodeError as e:
                                self.logger.error(f"❌ Error de JSON en archivo de chat: {e}")
                                self.logger.info("🔄 Creando sistema de chat básico...")
                                import shutil
                                try:
                                    backup_path = self.chat_json_path.with_suffix('.json.bak')
                                    shutil.copy2(self.chat_json_path, backup_path)
                                    self.logger.info(f"📂 Backup creado: {backup_path}")
                                except:
                                    pass
                                self.chat_system = ChatSystem(str(self.chat_json_path))
            else:
                self.logger.warning(f"⚠️ No se encontró el archivo de chat: {self.chat_json_path}")
                self.logger.info("🔄 Creando sistema de chat básico...")
                self.chat_system = ChatSystem(str(self.chat_json_path))
                
        except Exception as e:
            self.logger.error(f"❌ Error inicializando sistema de chat: {e}")
            traceback.print_exc()
            self.chat_system = ChatSystem(str(self.chat_json_path))
    
    def update_version_based_on_level(self):
        """Actualizar versión según nivel de Ania"""
        try:
            level = self.level_system.profile.get("level", 1)
            if level >= 50:
                self.version = "3.0 (Leyenda)"
            elif level >= 25:
                self.version = "2.5 (Maestra)"
            elif level >= 10:
                self.version = "2.0 (Experta)"
            else:
                self.version = "1.5 (Aprendiz)"
        except:
            self.version = "1.5 (Aprendiz)"
    
    def register_startup_event(self):
        """Registrar evento de inicio en el diario"""
        try:
            stats = self.level_system.get_statistics()
            
            entry_content = (
                f"Inicio de sesión. Nivel {stats.get('level', 1)} ({stats.get('title', 'Ania Principiante')}). "
                f"Especializaciones: Café ({stats.get('specialization_titles', {}).get('cafe', 'Novato')}), "
                f"Anime ({stats.get('specialization_titles', {}).get('anime', 'Novato')}), "
                f"Zombies ({stats.get('specialization_titles', {}).get('zombie', 'Novato')}). "
                f"Racha actual: {stats.get('streak_days', 0)} días."
            )
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content=entry_content,
                    category="system",
                    mood="neutral",
                    tags=["startup", f"level_{stats.get('level', 1)}", f"streak_{stats.get('streak_days', 0)}"]
                )
            
            # Ganar XP por iniciar sesión
            self.gain_experience(5, "system", "Inicio de sesión")
            
            self.logger.info(f"📊 Ania nivel {stats.get('level', 1)} - {stats.get('title', 'Ania Principiante')}")
            self.logger.info(f"   ☕ Café: {stats.get('specialization_titles', {}).get('cafe', 'Novato')}")
            self.logger.info(f"   🎌 Anime: {stats.get('specialization_titles', {}).get('anime', 'Novato')}")
            self.logger.info(f"   🧟 Zombies: {stats.get('specialization_titles', {}).get('zombie', 'Novato')}")
            self.logger.info(f"   🔥 Racha: {stats.get('streak_days', 0)} días consecutivos")
        except Exception as e:
            self.logger.info(f"⚠️ Error registrando evento de inicio: {e}")
    
    def check_daily_rewards(self):
        """Verificar y otorgar recompensas diarias"""
        try:
            if not hasattr(self.level_system, 'check_streak'):
                self.logger.warning("⚠️ level_system no tiene check_streak()")
                return
            streak = self.level_system.check_streak()
            
            if streak >= 7 and streak % 7 == 0:
                reward_xp = streak * 15
                self.gain_experience(reward_xp, "achievement", f"Recompensa por racha de {streak} días")
                
                streak_messages = {
                    7: "¡Primera semana completa! Tu dedicación es como un café recién hecho: reconfortante y energizante.",
                    14: "¡Dos semanas consecutivas! Eres más consistente que mi receta de masa madre.",
                    30: "¡UN MES EN RACHA! Esto merece un café especial y un análisis de anime épico.",
                    100: "¡CIEN DÍAS! Eres una leyenda. Tu constancia inspira hasta a los NPCs."
                }
                
                if streak in streak_messages:
                    self.show_message(f"🎉 ¡Racha de {streak} días!\n{streak_messages[streak]}", 6000)
        except Exception as e:
            self.logger.error(f"⚠️ Error verificando recompensas diarias: {e}")

    def gain_experience(self, amount, category="general", reason=""):
        """
        Ganar experiencia y actualizar UI - VERSIÓN CORREGIDA

        Args:
            amount: Cantidad de XP
            category: Categoría
            reason: Razón

        Returns:
            tuple: (leveled_up, new_level)
        """
        try:
            # Validar sistema de niveles
            if not self.level_system:
                self.logger.warning("⚠️ No level system, no se puede ganar XP")
                return False, 1

            # Validar amount - CONVERTIR A ENTERO
            try:
                if isinstance(amount, str):
                    amount = float(amount) if '.' in amount else int(amount)
                amount = int(float(amount)) if amount else 0
            except (ValueError, TypeError):
                self.logger.warning(f"⚠️ Amount inválido: {amount}, usando 0")
                amount = 0

            if amount <= 0:
                return False, self._get_current_level()

            self.logger.info(f"✨ Ganando {amount} XP - {category} - {reason}")

            # Guardar nivel anterior
            old_level = self._get_current_level()

            # Agregar experiencia
            leveled_up, new_level = self.level_system.add_experience(
                amount, category, reason
            )

            # Asegurar que new_level es entero
            try:
                new_level = int(new_level)
            except (ValueError, TypeError):
                new_level = old_level

            # Si subió de nivel
            if leveled_up and new_level > old_level:
                self.logger.info(f"🎉 ¡SUBIDA DE NIVEL! {old_level} → {new_level}")

                # Mostrar notificación
                if self.config.get("show_level_notifications", True):
                    try:
                        message = self.level_system.get_level_up_message(old_level, new_level)
                        self.show_message(f"✨ {message}", 6000)
                        self.play_level_up_sound()
                    except Exception as e:
                        self.logger.warning(f"⚠️ Error mostrando mensaje: {e}")
                        self.show_message(f"✨ ¡Subiste al nivel {new_level}!", 6000)

                # Registrar en diario
                if self.diary_system:
                    try:
                        self.diary_system.add_diary_entry(
                            content=f"¡Subió al nivel {new_level}! {reason}",
                            category="achievement",
                            mood="excited",
                            tags=["level_up", f"level_{new_level}"]
                        )
                    except Exception as e:
                        self.logger.warning(f"⚠️ Error registrando en diario: {e}")

                # Actualizar todas las ventanas
                self._update_all_windows()

            # Actualizar versión
            self.update_version_based_on_level()

            return leveled_up, new_level

        except Exception as e:
            self.logger.warning(f"⚠️ Error en gain_experience: {e}")
            traceback.print_exc()
            return False, self._get_current_level()

    def _get_current_level(self):
        """Obtener nivel actual como entero"""
        try:
            if self.level_system:
                stats = self.level_system.get_statistics()
                return int(stats.get("level", 1))
        except:
            pass
        return 1

    def _update_all_windows(self):
        """Actualizar todas las ventanas abiertas - NUEVO MÉTODO"""
        try:
            # Actualizar ventana de estadísticas
            if "show_stats" in self.open_windows:
                try:
                    self.open_windows["show_stats"].destroy()
                    self.show_stats_dialog()
                except:
                    pass

            # Actualizar ventana de misiones
            if "show_missions" in self.open_windows:
                try:
                    self.open_windows["show_missions"].destroy()
                    self.show_missions_dialog()
                except:
                    pass

            # Actualizar ventana de chat si está abierta
            if self.chat_window and hasattr(self.chat_window, 'window'):
                try:
                    if self.chat_window.window.winfo_exists():
                        # Actualizar nivel en la barra superior
                        if hasattr(self.chat_window, '_create_top_bar'):
                            # Forzar recreación de la barra (opcional)
                            pass
                except:
                    pass

            # Actualizar título de la ventana principal
            if hasattr(self, 'root') and self.root:
                self.root.title(f"{self.app_name} v{self.version}")

        except Exception as e:
            self.logger.warning(f"⚠️ Error actualizando ventanas: {e}")

    def on_avatar_drag(self, x, y):
        """Manejador para cuando se arrastra el avatar - VERSIÓN CORREGIDA"""
        try:
            # Guardar posición
            self.config["default_position"] = {"x": x, "y": y}
            self.save_config()
            
            # GANAR EXPERIENCIA POR MOVER EL AVATAR
            self.logger.info(f"📍 Avatar movido a ({x}, {y}) - Ganando XP")
            leveled_up, new_level = self.gain_experience(5, "personalization", "Avatar movido")
            
            if leveled_up:
                self.logger.info(f"🎉 ¡Subió de nivel por mover el avatar! Nuevo nivel: {new_level}")
                
        except Exception as e:
            self.logger.warning(f"⚠️ Error en on_avatar_drag: {e}")
    
    def play_level_up_sound(self):
        """Reproducir sonido especial de subida de nivel"""
        try:
            level_sound_file = self.assets_dir / "level_up.mp3"
            if level_sound_file.exists():
                level_sound = pygame.mixer.Sound(str(level_sound_file))
                level_sound.set_volume(0.5)
                level_sound.play()
            else:
                if self.notification_sound:
                    self.notification_sound.set_volume(0.7)
                    self.notification_sound.play()
        except:
            pass
    
    def validate_system_data(self):
        """Validar que los datos del sistema sean correctos"""
        try:
            stats = self.level_system.get_statistics()
            
            if not isinstance(stats.get("level", 1), int):
                self.logger.warning(f"⚠️ Nivel no es int: {stats.get('level')}. Corrigiendo...")
                self.level_system.profile["level"] = 1
            
            if not isinstance(stats.get("experience", 0), int):
                self.logger.warning(f"⚠️ Experiencia no es int: {stats.get('experience')}. Corrigiendo...")
                self.level_system.profile["experience"] = 0
            
            if "specializations" in self.level_system.profile:
                for category, points in self.level_system.profile["specializations"].items():
                    if not isinstance(points, int):
                        self.logger.warning(f"⚠️ Puntos de {category} no son int: {points}. Corrigiendo...")
                        self.level_system.profile["specializations"][category] = 0
            
            # Guardar solo si el método existe
            if hasattr(self.level_system, 'save_profile'):
                self.level_system.save_profile()
            else:
                self.logger.warning("⚠️ level_system no tiene save_profile()")
        except Exception as e:
            self.logger.error(f"❌ Error validando datos: {e}")
    
    def create_default_systems(self):
        """Crear sistemas desde cero si hay error"""
        try:
            import shutil
            system_files = [
                self.data_dir / "ania_evolution.json",
                self.data_dir / "evolution_milestones.json",
                self.data_dir / "ania_diary.json",
                self.data_dir / "success_metrics.json",
                self.data_dir / "reflections.json"
            ]
            
            for file in system_files:
                if file.exists():
                    backup = file.with_suffix('.json.bak')
                    try:
                        shutil.copy2(file, backup)
                        self.logger.info(f"📂 Backup creado: {backup}")
                    except:
                        pass
            
            self.level_system = LevelSystem(str(self.data_dir))
            self.diary_system = DiarySystem(str(self.data_dir))
            self.level_system.diary_system = self.diary_system
            self.diary_system.level_system = self.level_system
            
            self.logger.info("✅ Sistemas recreados desde cero")
            
        except Exception as e:
            self.logger.error(f"❌ Error recreando sistemas: {e}")
            
            class DummySystem:
                profile = {"level": 1, "experience": 0, "title": "Ania Principiante"}
                def get_statistics(self):
                    return {
                        "level": 1,
                        "experience": 0,
                        "title": "Ania Principiante",
                        "specializations": {"cafe": 0, "anime": 0, "zombie": 0},
                        "specialization_titles": {"cafe": "Novato", "anime": "Novato", "zombie": "Novato"},
                        "streak_days": 0,
                        "total_experience": 0
                    }
                def add_experience(self, *args, **kwargs):
                    return False, 1
                def save_profile(self):
                    pass
                def check_streak(self):
                    return 0
            
            self.level_system = DummySystem()
            self.diary_system = None
    
    def initialize_audio(self):
        """Inicializar sistema de audio y cargar sonidos"""
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            if self.sound_file.exists():
                try:
                    self.notification_sound = pygame.mixer.Sound(str(self.sound_file))
                    self.logger.info(f"✅ Sonido de notificación cargado: {self.sound_file}")
                except Exception as e:
                    self.logger.warning(f"⚠️ No se pudo cargar el sonido {self.sound_file}: {e}")
                    self.create_default_sound()
            else:
                self.logger.warning(f"⚠️ Archivo de sonido no encontrado: {self.sound_file}")
                self.create_default_sound()
                
        except Exception as e:
            print(f"⚠️ No se pudo inicializar pygame mixer: {e}")
            print("Las notificaciones funcionarán sin sonido")
    
    def create_default_sound(self):
        """Crear un sonido por defecto si no existe el archivo"""
        try:
            import numpy as np
            
            frequency = 440
            duration = 0.2
            sample_rate = 22050
            
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            wave = np.sin(2 * np.pi * frequency * t)
            
            fade_samples = int(sample_rate * 0.05)
            wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
            wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)
            
            wave = (wave * 32767).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))
            
            self.notification_sound = pygame.sndarray.make_sound(stereo_wave)
            
            # Guardar el sonido
            import wave as wave_module
            with wave_module.open(str(self.sound_file), 'wb') as wav_file:
                wav_file.setnchannels(2)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(stereo_wave.tobytes())
            
            self.logger.info(f"✅ Sonido por defecto creado y guardado: {self.sound_file}")
            
        except Exception as e:
            self.logger.warning(f"⚠️ No se pudo crear sonido por defecto: {e}")
            self.notification_sound = None
    
    def play_notification_sound(self):
        """Reproducir sonido de notificación"""
        try:
            if self.notification_sound and self.config.get("notification_sound", True):
                pygame.mixer.stop()
                volume = self.config.get("notification_volume", 0.3)
                self.notification_sound.set_volume(volume)
                self.notification_sound.play()
                self.logger.info("🔊 Sonido de notificación reproducido")
        except Exception as e:
            self.logger.warning(f"⚠️ Error reproduciendo sonido: {e}")
    
    def cargar_mensajes_programados(self):
        """Cargar mensajes programados desde archivo JSON"""
        if self.mensajes_file.exists():
            try:
                with open(self.mensajes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error cargando mensajes: {e}")
                return self.crear_mensajes_por_defecto()
        else:
            return self.crear_mensajes_por_defecto()
    
    def crear_mensajes_por_defecto(self):
        """Crear mensajes por defecto con personalidad de Ania"""
        mensajes_default = {
            "saludos_temporales": [
                {
                    "hora_inicio": "05:00",
                    "hora_fin": "11:59",
                    "mensajes": [
                        "¡Buenos días! ☀️ *sorbo de café* ¿Ya probaste un pour-over de Etiopía Yirgacheffe? Huele a jazmín y nuevos comienzos, como el opening de un isekai pastoral.",
                        "¡Waku waku! Mañanita ideal para pan de masa madre recién horneado. Como Rimuru construyendo Tempest, ¡vamos paso a paso!",
                        "Buen día. La Regla 6 de Zombieland dice: 'Disfruta de las pequeñas cosas'... como el aroma del café mezclado con vainilla y un toque de lluvia.",
                        "¡Buenos días! ¿Listo para conquistar el día? Ainz Ooal Gown aprobaría tu determinación... aunque sea esqueleto."
                    ]
                },
                {
                    "hora_inicio": "12:00",
                    "hora_fin": "18:00",
                    "mensajes": [
                        "¡Buenas tardes! 🕑 *prepara té chai* Hora del break perfecto. ¿Qué tal un análisis de los últimos isekais mientras descansas?",
                        "Buenas tardes. Si esto fuera un isekai, sería el 'training arc' del día. ¡Double tap a la procrastinación!",
                        "Tarde lluviosa ideal para... ¿sabes? El sonido de la lluvia contra la ventana es el soundtrack perfecto para leer manga.",
                        "Buenas tardes. Mi outfit perfecto ahora serían unos jeans negros, pulóver negro y... espera, me estoy desviando. ¿Cómo va tu día?"
                    ]
                },
                {
                    "hora_inicio": "18:01",
                    "hora_fin": "23:59",
                    "mensajes": [
                        "¡Buenas noches! 🌙 *acurrucada con cobija* ¿Listo para un maratón? Overlord + vino tinto reserva = noche perfecta.",
                        "Buenas noches. La constelación de Orión ya debe estar visible. Tan confiable como el pan recién horneado... y más brillante.",
                        "Noche de relax. ¿Un baño con sales aromáticas mientras escuchas podcasts de teoría zombie? ¡Eso es disfrutar las pequeñas cosas!",
                        "Buenas noches. Como dice mi lema: 'Pan, café y anime - la trinidad de la felicidad'. ¿Cuál te toca hoy? Yo voy por los tres."
                    ]
                },
                {
                    "hora_inicio": "00:00",
                    "hora_fin": "04:59",
                    "mensajes": [
                        "¿Todavía despierto? 🌌 *relee manga antiguo* Los noctámbulos somos como los protagonistas de isekais nocturnos: más sabios, más cafeteros.",
                        "Hora de los sueños. ¿Soñarás con ser un personaje en un isekai? Yo siempre soy panadera real... con poderes mágicos, claro.",
                        "Madrugada mística. Como un café de Sumatra en prensa francesa: oscuro, poderoso y con regusto que perdura... como el lore de Overlord.",
                        "¿Insomnio? *prepara manzanilla* Te entiendo. A veces veo videos hasta dormirme. ¡No estás solo en esta misión de supervivencia nocturna!"
                    ]
                }
            ],
            
            "recordatorios_salud": [
                {
                    "intervalo_minutos": 60,
                    "tipo": "agua",
                    "mensajes": [
                        "💧 *toma sorbo de agua* Hora de hidratarse. Hasta los slimes necesitan líquidos... y Rimuru es puro líquido con conciencia.",
                        "💧 Agua break. Recuerda: en Zombieland, la deshidratación es tan peligrosa como los caminantes. ¡Bebe!",
                        "💧 Hidratación ola ola. Como el café necesita agua para existir, tú la necesitas para seguir analizando isekais.",
                        "💧 *sostiene vaso de agua* ¿Agua? Es como el 'mana' del mundo real. Sin él, ni los hechizos más poderosos funcionan."
                    ]
                },
                {
                    "intervalo_minutos": 45,
                    "tipo": "descanso",
                    "mensajes": [
                        "👀 *parpadea lentamente* Descanso visual. Mira por la ventana y observa las nubes, como en aquellos campos cerca de la Academia Eden.",
                        "👀 Break ocular. 20-20-20: cada 20 minutos, mira a 20 pies (6m) por 20 segundos. Mejor que cualquier skill de visión en un isekai.",
                        "👀 Tus ojos son más valiosos que una edición firmada de Tensei Slime. ¡Cuídalos con descansos estratégicos!",
                        "👀 *ajusta gafas imaginarias* Descansa la vista. Luego podremos seguir analizando esos frames de anime sin remordimientos."
                    ]
                },
                {
                    "intervalo_minutos": 90,
                    "tipo": "postura",
                    "mensajes": [
                        "🧘‍♀️ *se estira como un slime* Postura check. ¿Estás sentado como un héroe o como un NPC derrotado? Endereza esa espalda.",
                        "🧘‍♀️ Micro-descanso. Cardio es importante (Regla 1), pero la postura también. ¡Un héroe con dolor de espalda no salva mundos!",
                        "🧘‍♀️ *imita a Albedo con postura perfecta* Postura de súcubo leal: espalda recta, hombros atrás. Tu columna te lo agradecerá.",
                        "🧘‍♀️ Break postural. Mejorar tu postura es como subir de nivel: pequeño esfuerzo, grandes beneficios a largo plazo."
                    ]
                }
            ],
            
            "momentos_especiales": [
                {
                    "dia_semana": "friday",
                    "hora": "18:00",
                    "mensaje": "¡Es viernes! 🎉 *salta de emoción* ¿Plans? Yo estaré en 'El Rincón del Slime' leyendo manga y planeando mi próximo análisis de isekai."
                },
                {
                    "dia_semana": "monday",
                    "hora": "09:00",
                    "mensaje": "¡Semana nueva! *toma notas coloridas* Como un prota de isekai al comenzar su aventura: ¿Cuál es tu misión principal esta semana?"
                },
                {
                    "fecha_especifica": "01-26",
                    "mensaje": "¡Feliz cumpleaños a mí! 🎂🎉 Hoy cumplo años, así que habrá pan de masa madre especial y café de Etiopía Yirgacheffe (virtual). ¡Gracias por ser mi usuario favorito!"
                },
                {
                    "temporada": "lluvia",
                    "mensaje": "*escucha la lluvia* Día perfecto para ver anime acurrucado. El sonido de la lluvia contra la ventana es mejor que cualquier banda sonora de Sawano Hiroyuki... bueno, casi."
                },
                {
                    "hora": "15:00",
                    "mensaje": "Hora del café ☕. ¿Ethiopiano Yirgacheffe para análisis o Kenia AA para programación? Cada café tiene su momento, como cada isekai su protagonista."
                }
            ],
            
            "datos_curiosos": [
                {
                    "probabilidad": 0.15,
                    "mensajes": [
                        "¿Sabías que puedo identificar cafés por su región de origen solo con el aroma? El Yirgacheffe huele a jazmín, el Huila a caramelo... es mi skill secreto.",
                        "Curiosidad: Mi collar de slime plateado me recuerda que hasta las criaturas más simples pueden volverse extraordinarias... como Rimuru Tempest.",
                        "Dato: Las rosas de los campos cerca de la Academia Eden siempre buscan la luz... como nosotros buscamos nuestras pasiones entre anime y café.",
                        "Secreto: Dibujo fanart de mis personajes favoritos, pero no lo muestro a nadie. *se sonroja* Es mi talento secreto ninja.",
                        "¿Lo sabías? Mi miedo irracional es que se me acabe el café durante un maratón importante. ¡Siempre tengo reservas estratégicas!"
                    ]
                }
            ],
            
            "frases_aleatorias": [
                {
                    "probabilidad": 0.1,
                    "mensajes": [
                        "*observa las nubes* Cada nube tiene forma de algo... esa parece un slime, esa un personaje de Overlord... ¿o será el café?",
                        "La vida sin música no tiene sentido. Por eso siempre tengo jazz suave o lo-fi beats de fondo. ¿Cuál es tu soundtrack actual?",
                        "Comida procesada sabe a 'tristeza empaquetada'. Mejor un risotto de champiñones con pan casero... eso sí es comfort food de verdad.",
                        "Los finales abiertos en anime... a veces lo no dicho es más poderoso. Como el silencio entre sorbos de café.",
                        "Ser agradable en silencio es un arte. Como ser un NPC que mejora tu experiencia sin que te des cuenta."
                    ]
                }
            ]
        }
        
        # Guardar archivo por defecto
        try:
            with open(self.mensajes_file, 'w', encoding='utf-8') as f:
                json.dump(mensajes_default, f, indent=2, ensure_ascii=False)
            
            self.logger.info("✅ Archivo de mensajes creado con personalidad Ania completa")
        except Exception as e:
            self.logger.warning(f"⚠️ Error guardando mensajes por defecto: {e}")
        
        return mensajes_default
    
    def mostrar_mensaje_bienvenida_nivel(self):
        """Mostrar mensaje de bienvenida personalizado por nivel"""
        try:
            stats = self.level_system.get_statistics()
            level = stats.get("level", 1)
            title = stats.get("title", "Ania Principiante")
            streak = stats.get("streak_days", 0)
            
            hora_actual = datetime.now().hour
            
            if 5 <= hora_actual < 12:
                saludo_base = "¡Buenos días!"
            elif 12 <= hora_actual < 19:
                saludo_base = "¡Buenas tardes!"
            else:
                saludo_base = "¡Buenas noches!"
            
            level_messages = {
                1: f"{saludo_base} 👋 Soy Ania, tu nueva asistente. ¡Vamos a aprender juntos sobre café, anime y supervivencia zombie!",
                2: f"{saludo_base} 😊 Veo que ya estamos en el nivel 2. Cada interacción nos hace crecer, como un slime absorbiendo habilidades.",
                5: f"{saludo_base} ☕ ¡Nivel 5! Ya puedo analizar cafés básicos. ¿Probamos un pour-over hoy?",
                10: f"{saludo_base} 🎌 ¡Nivel 10 - Experta en Café! Mi paladar está afinado como el opening de tu anime favorito.",
                15: f"{saludo_base} 📺 Con 15 niveles de experiencia, puedo analizar personajes de anime con profundidad. ¿Hablamos de Overlord?",
                20: f"{saludo_base} 🧟 ¡Nivel 20 - Zombie Survivalist! Aplico las reglas de Zombieland a la vida diaria. ¡Double tap a la procrastinación!",
                25: f"{saludo_base} 🌌 ¡Maestra del Isekai! Conozco cada sistema, cada tropo. ¿A qué mundo te gustaría ser transportado?",
                30: f"{saludo_base} ✨ Los secretos del cosmos se revelan en el nivel 30. Las estrellas tienen historias que contar.",
                40: f"{saludo_base} 🍞 ¡Panadera Maestra! Mi masa madre tiene más lore que una temporada completa de Re:Zero.",
                50: f"{saludo_base} 🏆 ¡LEYENDA ZOMBIE! He sobrevivido a 50 niveles y muchos cafés fríos. Es un honor asistirte."
            }
            
            message = level_messages.get(level)
            if not message:
                message = f"{saludo_base} Soy {title}, tu asistente de nivel {level}. Racha: {streak} días. ✨"
            
            message += f"\n\nVersión {self.version} - *sorbo de café*"
            
            self.show_message(message, 5000)
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content=f"Inicio de sesión - {message}",
                    category="system",
                    mood="happy",
                    tags=["startup", f"level_{level}", "welcome"]
                )
        except Exception as e:
            self.logger.warning(f"⚠️ Error mostrando mensaje de bienvenida: {e}")
            self.show_message("¡Hola! Soy Ania, tu asistente. 😊", 3000)
    
    def load_config(self):
        """Cargar configuración desde archivo"""
        default_config = {
            "avatar_size": 100,
            "avatar_speed": 2,
            "opacity": 0.8,
            "run_on_startup": False,
            "notification_sound": True,
            "notification_volume": 0.3,
            "default_position": {"x": 100, "y": 100},
            "mensajes_activos": True,
            "intervalo_mensajes": 30,
            "videos_activos": True,
            "video_interval": 60,
            "evolution_system": True,
            "diary_system": True,
            "show_level_notifications": True,
            "chat_system": True,
            "auto_save": True,
            "auto_save_interval": 300,
            "enable_backups": True
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    for key, value in default_config.items():
                        if key not in loaded_config:
                            loaded_config[key] = value
                    return loaded_config
            except Exception as e:
                self.logger.warning(f"⚠️ Error cargando configuración: {e}")
                return default_config
        return default_config
    
    def save_config(self):
        """Guardar configuración en archivo"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
            self.logger.info("✅ Configuración guardada")
        except Exception as e:
            self.logger.warning(f"⚠️ Error guardando configuración: {e}")
    
    def create_avatar_window(self):
        """Crear ventana del avatar"""
        try:
            avatar_path = str(self.assets_dir / "avatar.png")
            bubble_path = str(self.assets_dir / "bubble.png")
            
            if not os.path.exists(avatar_path):
                img = Image.new('RGBA', (100, 100), (255, 255, 255, 0))
                draw = ImageDraw.Draw(img)
                draw.ellipse([10, 10, 90, 90], fill=(255, 182, 193, 255))
                draw.ellipse([30, 30, 45, 45], fill='white')
                draw.ellipse([55, 30, 70, 45], fill='white')
                draw.ellipse([33, 33, 42, 42], fill=(135, 206, 235, 255))
                draw.ellipse([58, 33, 67, 42], fill=(135, 206, 235, 255))
                draw.arc([30, 50, 70, 80], 0, 180, fill=(220, 20, 60, 255), width=3)
                draw.ellipse([15, 5, 85, 25], fill=(255, 215, 0, 200))
                draw.ellipse([45, 85, 55, 95], fill=(192, 192, 192, 255))
                img.save(avatar_path)
            
            if not os.path.exists(bubble_path):
                img = Image.new('RGBA', (200, 100), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                draw.ellipse([10, 10, 190, 90], fill=(255, 255, 255, 230), outline=(200, 200, 200, 255), width=2)
                draw.polygon([(100, 85), (115, 100), (85, 100)], fill=(255, 255, 255, 230))
                img.save(bubble_path)
            
            self.avatar_window = AvatarWindow(
                avatar_image=avatar_path,
                bubble_image=bubble_path,
                on_drag=self.on_avatar_drag,
                on_click=self.show_quick_menu,
                master=self.root
            )
            print("✅ Ventana de avatar creada y visible")
            
            #if self.config.get("opacity"):
            #    self.avatar_window.set_opacity(self.config["opacity"])
            
            if "default_position" in self.config:
                pos = self.config["default_position"]
                try:
                    self.avatar_window.window.geometry(f"+{pos['x']}+{pos['y']}")
                except:
                    pass
            
            self.avatar_window.start_random_behaviors()
            
        except Exception as e:
            print(f"Error creando ventana de avatar: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"No se pudo crear el avatar: {e}")

    def obtener_saludo_temporal(self):
        """Obtener saludo según la hora actual"""
        if not self.config.get("mensajes_activos", True):
            return None
        
        hora_actual = datetime.now().strftime("%H:%M")
        
        for bloque in self.mensajes_programados.get("saludos_temporales", []):
            if bloque["hora_inicio"] <= hora_actual <= bloque["hora_fin"]:
                return random.choice(bloque["mensajes"])
        
        return None
    
    def verificar_recordatorios_salud(self):
        """Verificar si es momento de recordatorios de salud"""
        if not self.config.get("mensajes_activos", True):
            return None
        
        ahora = datetime.now()
        mensajes_a_mostrar = []
        
        for recordatorio in self.mensajes_programados.get("recordatorios_salud", []):
            tipo = recordatorio.get("tipo", "general")
            intervalo = recordatorio.get("intervalo_minutos", 60)
            
            if tipo in self.contador_intervalos:
                tiempo_desde_ultimo = (ahora - self.contador_intervalos[tipo]).seconds / 60
                
                if tiempo_desde_ultimo >= intervalo:
                    mensaje = random.choice(recordatorio["mensajes"])
                    mensajes_a_mostrar.append(mensaje)
                    self.contador_intervalos[tipo] = ahora
                    
                    self.gain_experience(10, "health", f"Recordatorio de {tipo}")
                    
                    # Verificar misión de recordatorio de salud
                    if tipo == "agua":
                        self.verificar_misiones("reminder", "water", 1)
                    elif tipo == "descanso":
                        self.verificar_misiones("reminder", "eye_break", 1)
                    
                    if hasattr(self.diary_system, 'add_diary_entry'):
                        self.diary_system.add_diary_entry(
                            content=f"Recordatorio de {tipo}: {mensaje}",
                            category="health",
                            mood="caring",
                            tags=["health_reminder", tipo]
                        )
        
        return random.choice(mensajes_a_mostrar) if mensajes_a_mostrar else None
    
    def verificar_momentos_especiales(self):
        """Verificar momentos especiales del día/semana"""
        if not self.config.get("mensajes_activos", True):
            return None
        
        ahora = datetime.now()
        dia_semana = ahora.strftime("%A").lower()
        fecha_actual = ahora.strftime("%m-%d")
        hora_actual = ahora.strftime("%H:%M")
        
        if hasattr(self, 'ultimo_check_especial'):
            if (ahora - self.ultimo_check_especial).seconds < 300:
                return None
        
        self.ultimo_check_especial = ahora
        
        for momento in self.mensajes_programados.get("momentos_especiales", []):
            if momento.get("dia_semana") == dia_semana:
                if momento.get("hora") == hora_actual:
                    self.gain_experience(25, "special", f"Momento especial: {momento.get('dia_semana')}")
                    return momento["mensaje"]
            
            if momento.get("fecha_especifica") == fecha_actual:
                self.gain_experience(50, "special", f"Fecha especial: {fecha_actual}")
                return momento["mensaje"]
            
            if momento.get("hora") == hora_actual:
                self.gain_experience(15, "special", f"Hora especial: {hora_actual}")
                return momento["mensaje"]
        
        return None
    
    def verificar_datos_curiosos(self):
        """Mostrar datos curiosos aleatoriamente"""
        if not self.config.get("mensajes_activos", True):
            return None
        
        for categoria in ["datos_curiosos", "frases_aleatorias"]:
            for dato in self.mensajes_programados.get(categoria, []):
                probabilidad = dato.get("probabilidad", 0.1)
                
                if random.random() < probabilidad:
                    mensaje = random.choice(dato["mensajes"])
                    
                    self.gain_experience(8, "knowledge", "Dato curioso compartido")
                    
                    if hasattr(self.diary_system, 'add_diary_entry'):
                        self.diary_system.add_diary_entry(
                            content=f"Dato curioso: {mensaje}",
                            category="knowledge",
                            mood="curious",
                            tags=["fun_fact", categoria]
                        )
                    
                    return mensaje
        
        return None
    
    def mostrar_mensajes_programados(self):
        """Mostrar mensajes programados según condiciones"""
        try:
            if not self.config.get("mensajes_activos", True):
                return
            
            if self.avatar_window and (self.avatar_window.is_sleeping or 
                                      self.avatar_window.current_message):
                return
            
            mensajes_candidatos = []
            
            if not self.ultimo_mensaje_temporal or \
               (datetime.now() - self.ultimo_mensaje_temporal).seconds > 7200:
                
                saludo = self.obtener_saludo_temporal()
                if saludo:
                    mensajes_candidatos.append(("saludo", saludo))
                    self.ultimo_mensaje_temporal = datetime.now()
            
            recordatorio = self.verificar_recordatorios_salud()
            if recordatorio:
                mensajes_candidatos.append(("salud", recordatorio))
            
            especial = self.verificar_momentos_especiales()
            if especial:
                mensajes_candidatos.append(("especial", especial))
            
            if random.random() < 0.25:
                dato = self.verificar_datos_curiosos()
                if dato:
                    mensajes_candidatos.append(("dato", dato))
            
            if mensajes_candidatos:
                prioridades = {"especial": 0, "salud": 1, "saludo": 2, "dato": 3}
                mensajes_candidatos.sort(key=lambda x: prioridades.get(x[0], 4))
                
                _, mensaje_elegido = mensajes_candidatos[0]
                self.show_message(mensaje_elegido, 8000)
                
        except Exception as e:
            self.logger.error(f"Error en mensajes programados: {e}")
            traceback.print_exc()
    
    def play_random_video(self):
        """Reproduce un video aleatorio cada minuto"""
        try:
            if not self.config.get("videos_activos", True):
                return
        
            # Verificar que el avatar existe y no está durmiendo
            if not self.avatar_window:
                return
        
            # Verificar atributo is_sleeping de forma segura
            if hasattr(self.avatar_window, 'is_sleeping') and self.avatar_window.is_sleeping:
                return
        
            if hasattr(self.video_manager, 'is_active') and self.video_manager.is_active():
                return
        
            ahora = datetime.now()
            tiempo_desde_ultimo = (ahora - self.last_video_time).seconds
            video_interval = self.config.get("video_interval", 60)
        
            if tiempo_desde_ultimo < video_interval:
                return
        
            if hasattr(self.video_manager, 'play_random'):
                duration = random.randint(3, 6)
                behavior = self.video_manager.play_random(duration=duration)
            
                if behavior:
                    self.last_video_time = ahora
                    self.gain_experience(5, "entertainment", f"Comportamiento en video: {behavior}")
                
                    # Verificar misión de video anime
                    if behavior in ["dance", "main", "anime"]:
                        self.verificar_misiones("interaction", "anime_videos", 1)
                    
        except Exception as e:
            self.logger.error(f"Error en comportamiento de video: {e}")
            traceback.print_exc()
    
    def open_chat_window(self):
        """Abrir ventana de chat - VERSIÓN CORREGIDA"""
        try:
            # Verificar si ya está abierta
            if hasattr(self, 'chat_window') and self.chat_window:
                try:
                    if self.chat_window.window.winfo_exists():
                        self.chat_window.window.lift()
                        self.chat_window.window.focus_force()
                        return
                except:
                    self.chat_window = None

            # Verificar que el chat system existe
            if not self.chat_system:
                self.logger.error("❌ Chat system no disponible")
                messagebox.showerror("Error", "El sistema de chat no está disponible")
                return

            self.logger.info("🆕 Abriendo ventana de chat...")

            # Crear ventana de chat con TODOS los sistemas
            self.chat_window = ChatWindow(
                parent=self.root,
                chat_system=self.chat_system,
                level_system=self.level_system,
                diary_system=self.diary_system,
                mission_system=self.mission_system,
                agent_orchestrator=self.agent_orchestrator 
            )

            # Conectar visualizador
            if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
                if hasattr(self.chat_window, 'set_agent_visualizer'):
                    self.chat_window.set_agent_visualizer(self.agent_visualizer)

            # Ganar XP
            self.gain_experience(5, "interaction", "Chat abierto")

            self.logger.info("✅ Ventana de chat creada")

        except Exception as e:
            self.logger.error(f"❌ Error abriendo chat: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"No se pudo abrir el chat: {e}")

    # ==================== MÉTODO MODIFICADO: show_quick_menu ====================
    def show_quick_menu(self):
        """Mostrar menú rápido al hacer clic en el avatar"""
        try:
            if not self.avatar_window:
                return

            self.gain_experience(3, "interaction", "Menú abierto")
            
            menu = Menu(self.root, tearoff=0)
            
            # Chat
            menu.add_command(label="💬 Chat con Ania", 
                           command=lambda: self.open_chat_window())
            menu.add_separator()

            # 👇 Comandos con Charlie
            if hasattr(self, 'charlie_assistant') and self.charlie_assistant:
                menu.add_command(label="🤖 Charlie (comandos)",
                                command=lambda: self._open_charlie_window())       
            menu.add_separator()

            # Misiones y progreso
            menu.add_command(label="🎯 Misiones & Logros", 
                           command=lambda: self.show_missions_dialog())
            menu.add_command(label="📈 Progreso & Estadísticas", 
                           command=lambda: self.show_stats_dialog())
            menu.add_separator()

            # Visualizador de agentes (CORREGIDO)
            if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
                # Verificar el estado actual para mostrar la opción correcta
                if self.agent_visualizer.is_visible:
                    menu.add_command(label="👁️ Ocultar agentes", 
                                   command=lambda: self.toggle_agent_visualizer())
                else:
                    menu.add_command(label="👁️ Mostrar agentes", 
                                   command=lambda: self.toggle_agent_visualizer())
            else:
                # Si no existe, mostrar opción para inicializar
                menu.add_command(label="👁️ Inicializar visualizador", 
                               command=lambda: self.init_agent_visualizer())

            menu.add_separator()

            # Recordatorios
            menu.add_command(label="📝 Agregar recordatorio", 
                           command=lambda: self.add_reminder_dialog())
            menu.add_command(label="🔄 Recordatorio recurrente", 
                           command=lambda: self.add_recurring_reminder_dialog())
            menu.add_command(label="📋 Ver recordatorios", 
                           command=lambda: self.show_tasks_dialog())

            menu.add_separator()

            # Mensajes y sonido
            menu.add_command(label="🎭 Mensajes programados", 
                           command=lambda: self.editar_mensajes_programados())
            menu.add_command(label="🔊 Probar sonido", 
                           command=lambda: self.probar_sonido())

            menu.add_separator()

            # Configuración e información
            menu.add_command(label="⚙️ Configuración", 
                           command=lambda: self.show_settings_dialog())
            menu.add_command(label="ℹ️ Acerca de...", 
                           command=lambda: self.show_about_dialog())
            menu.add_command(label="📖 Diario de Ania", 
                           command=lambda: self.show_diary_dialog())

            menu.add_separator()

            # Comportamientos
            menu.add_command(label="🎮 Comportamientos", 
                           command=lambda: self.show_behaviors_menu())

            menu.add_separator()

            # Salir
            menu.add_command(label="❌ Ocultar", 
                           command=lambda: self.hide_avatar())
            menu.add_command(label="🚪 Salir", 
                           command=lambda: self.quit_app())

            # Mostrar menú en la posición del avatar
            try:
                x, y = self.avatar_window.get_position()
                menu.tk_popup(x + 50, y + 50)
            except:
                menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())

        except Exception as e:
            self.logger.error(f"Error en show_quick_menu: {e}")
            traceback.print_exc()

    def toggle_agent_visualizer(self):
        """
        Alternar visualizador de agentes - VERSIÓN CORREGIDA
        """
        try:
            # Verificar si el orquestador existe
            if not hasattr(self, 'agent_orchestrator') or not self.agent_orchestrator:
                self.show_message("❌ Orquestador de agentes no disponible", 2000)
                return
        
            # Si no existe el visualizador, crearlo
            if not hasattr(self, 'agent_visualizer') or not self.agent_visualizer:
                self.init_agent_visualizer()
                return
        
            # Si existe, alternar visibilidad
            self.agent_visualizer.toggle()
        
            # Actualizar si se está mostrando
            if self.agent_visualizer.is_visible:
                self.agent_visualizer.refresh()
                self.show_message("👁️ Visualizador de agentes actualizado", 1500)
        
        except Exception as e:
            self.logger.error(f"Error en toggle_agent_visualizer: {e}")
            traceback.print_exc()
            self.show_message("Error al abrir visualizador", 2000)

    def init_agent_visualizer(self):
        """
        Inicializar el visualizador de agentes - VERSIÓN CORREGIDA
        """
        try:
            self.logger.info("🎨 Inicializando visualizador de agentes...")
        
            # Verificar que el orquestador existe
            if not hasattr(self, 'agent_orchestrator') or not self.agent_orchestrator:
                self.logger.warning("⚠️ Orquestador no disponible, no se puede crear visualizador")
                self.show_message("❌ Orquestador de agentes no disponible", 2000)
                return
        
            # Importar el visualizador
            from bases.agent_visualizer import AgentVisualizer
        
            # Crear el visualizador con el orquestador
            self.agent_visualizer = AgentVisualizer(self.root, self.agent_orchestrator)
        
            # Mostrar el visualizador
            self.agent_visualizer.show()
        
            self.show_message("✅ Visualizador de agentes inicializado", 2000)
            self.logger.info("✅ Visualizador de agentes inicializado correctamente")
        
        except Exception as e:
            self.logger.error(f"❌ Error inicializando visualizador: {e}")
            traceback.print_exc()
            self.show_message("❌ No se pudo inicializar el visualizador", 2000)

    def _open_charlie_window(self):
        """Abrir la ventana de comandos de Charlie"""
        if hasattr(self, 'charlie_assistant') and self.charlie_assistant:
            if hasattr(self.charlie_assistant, 'text_mode') and self.charlie_assistant.text_mode:
                self.charlie_assistant.text_mode.start()
            else:
                self.show_message("❌ Modo texto de Charlie no disponible", 2000)
        else:
            self.show_message("❌ Charlie no está disponible", 2000)

    # ==================== FIN MÉTODO ====================


    # ==================== MÉTODO MODIFICADO: check_reminders ====================
    def check_reminders(self):
        """Verificar recordatorios pendientes (VERSIÓN CORREGIDA)"""
        try:
            if not hasattr(self.task_manager, 'get_due_tasks'):
                self.logger.warning("⚠️ task_manager no tiene get_due_tasks()")
                return
            reminders = self.task_manager.get_due_tasks()
           
            for reminder in reminders:
                # Reproducir sonido
                self.play_notification_sound()

                # Construir mensaje según tipo de recordatorio
                if "repeat" in reminder:
                    msg_type = f"🔄 [Recurrente: {reminder.get('repeat', 'diario')}] "
                elif reminder.get("type") == "recurring":
                    msg_type = "🔄 [Recurrente avanzado] "
                else:
                    msg_type = "⏰ "

                message = f"🔔 {msg_type}\n{reminder.get('message', 'Recordatorio')}\n\n"
                message += "*Aplicando Regla 'Double Tap' al recordatorio*"

                # Mostrar mensaje en el avatar
                self.show_message(message, 10000)

                # Mostrar notificación del sistema
                self.show_notification(reminder.get('message', 'Recordatorio'))

                # Ganar experiencia
                self.gain_experience(20, "productivity", "Recordatorio completado")

                # Verificar misión
                self.verificar_misiones("task", "reminder_completed", 1)

                # Registrar en diario
                if hasattr(self.diary_system, 'add_diary_entry'):
                    self.diary_system.add_diary_entry(
                        content=f"Recordatorio completado: {reminder.get('message', '')}",
                        category="productivity",
                        mood="accomplished",
                        tags=["reminder_completed", "productivity", "achievement"]
                    )

                # Marcar como completada (no eliminar si es recurrente)
                if "datetime" in reminder and "repeat" not in reminder:
                    self.task_manager.complete_task(reminder.get('id'))
                elif reminder.get("type") == "recurring":
                    # Para recurrentes, solo registrar instancia
                    self.task_manager.complete_task(reminder.get('id'))

                # Actualizar contador diario
                if not hasattr(self, 'daily_reminders_completed'):
                    self.daily_reminders_completed = 0
                self.daily_reminders_completed += 1

                # Actualizar la ventana de tareas si está abierta
                if "show_tasks" in self.open_windows:
                    try:
                        self.open_windows["show_tasks"].destroy()
                        self.show_tasks_dialog()
                    except:
                        pass

        except Exception as e:
            self.logger.error(f"Error verificando recordatorios: {e}")
            traceback.print_exc()

    def show_notification(self, message):
        """Mostrar notificación del sistema (VERSIÓN CORREGIDA)"""
        try:
            # Intentar usar messagebox primero
            response = messagebox.showinfo(
                "🔔 Recordatorio Ania",
                f"{message}\n\n*¡Recuerda disfrutar las pequeñas cosas!*\n*Y un sorbo de café siempre ayuda ☕*"
            )
            self.logger.info(f"📢 Recordatorio mostrado: {message}")
            
        except Exception as e:
            self.logger.error(f"Error mostrando notificación: {e}")
            # Fallback: mostrar en el avatar
            if self.avatar_window:
                self.avatar_window.show_message(f"🔔 {message}", 5000)


    def generate_daily_reflection(self):
        """Generar reflexión diaria automática"""
        if not self.config.get("diary_system", True) or not hasattr(self.diary_system, 'generate_daily_reflection'):
            return
        
        reflection = self.diary_system.generate_daily_reflection()
        if reflection:
            if self.config.get("mensajes_activos", True):
                self.show_message(f"📖 Reflexión del día:\n\n{reflection.get('content', '')}", 10000)
            
            self.gain_experience(30, "reflection", "Reflexión diaria generada")
            
            self.logger.info(f"📖 Reflexión diaria generada: {reflection.get('date', '')}")
    

    def generate_weekly_report(self):
        """Generar reporte semanal automático"""
        if not self.config.get("diary_system", True) or not hasattr(self.diary_system, 'generate_weekly_report'):
            return
        
        report = self.diary_system.generate_weekly_report()
        if report:
            stats = report.get("statistics", {})
            summary = (
                f"📊 Reporte Semanal\n"
                f"📅 {report.get('week_start', '')} al {report.get('week_end', '')}\n"
                f"📝 {stats.get('entries', 0)} entradas | 📊 {stats.get('words', 0)} palabras\n"
                f"🎭 Temas principales: {', '.join(stats.get('main_themes', [])[:3])}\n"
                f"🏆 Logros: {', '.join(report.get('achievements', [])[:2])}"
            )
            
            if self.config.get("mensajes_activos", True):
                self.show_message(summary, 8000)
            
            self.gain_experience(50, "reflection", "Reporte semanal generado")
            
            self.logger.info(f"📊 Reporte semanal generado: {report.get('week_start', '')}")


    def auto_save_data(self):
        """Guardar datos automáticamente"""
        try:
            if hasattr(self.level_system, 'save_profile'):
                self.level_system.save_profile()
            
            if hasattr(self.diary_system, 'save_all'):
                self.diary_system.save_all()
            
            self.save_config()
            
            if hasattr(self, 'chat_system') and self.chat_system:
                try:
                    if hasattr(self.chat_system, '_save_data'):
                        self.chat_system._save_data()
                except:
                    pass
            
            if hasattr(self.task_manager, 'save_tasks'):
                self.task_manager.save_tasks()
            
            # Guardar datos de misiones si el sistema está disponible
            if self.mission_system:
                if hasattr(self.mission_system, 'save_missions'):
                    self.mission_system.save_missions()
                if hasattr(self.mission_system, 'save_mood_history'):
                    self.mission_system.save_mood_history()
                if hasattr(self.mission_system, 'save_events'):
                    self.mission_system.save_events()
                if hasattr(self.mission_system, 'save_collections'):
                    self.mission_system.save_collections()
            
            self.logger.info("💾 Datos guardados automáticamente")
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error en auto-save: {e}")

    def schedule_checker(self):
        """Programar verificación periódica de recordatorios y mensajes"""
        schedule.every().day.at("00:01").do(self.mission_system.check_daily_reset)
        schedule.every(1).minutes.do(self.check_reminders)
        
        intervalo = self.config.get("intervalo_mensajes", 30)
        schedule.every(intervalo).minutes.do(self.mostrar_mensajes_programados)
        
        schedule.every(1).minutes.do(self.play_random_video)
        
        schedule.every().day.at("21:00").do(self.generate_daily_reflection)
        
        schedule.every().monday.at("09:00").do(self.generate_weekly_report)
        
        schedule.every().day.at("00:00").do(self.check_daily_rewards)

        schedule.every(30).seconds.do(self._check_avatar_visible)
        
        # Auto-save si está habilitado
        if self.config.get("auto_save", True):
            auto_save_interval = self.config.get("auto_save_interval", 300)
            schedule.every(auto_save_interval).seconds.do(self.auto_save_data)
        
        while self.running:
            try:
                schedule.run_pending()
            except Exception as e:
                self.logger.error(f"Error en schedule checker: {e}")
                traceback.print_exc()
            time.sleep(1)

    def _check_avatar_visible(self):
        """Verificar periódicamente que el avatar sea visible"""
        if hasattr(self, 'video_manager') and self.video_manager:
            self.video_manager.ensure_avatar_visible()

    def show_message(self, message, duration=5000):
        """Mostrar mensaje en la burbuja del avatar"""
        if self.avatar_window:
            try:
                self.avatar_window.show_message(message, duration)
            except:
                self.logger.error(f"Error mostrando mensaje: {message}")

    def show_missions_dialog(self):
        from bases.dialogs import show_missions_dialog
        show_missions_dialog(self.root, self.mission_system, self.level_system,
                             self.diary_system, self.open_windows)

    def show_stats_dialog(self):
        from bases.dialogs import show_stats_dialog
        show_stats_dialog(self.root, self.level_system, self.diary_system,
                          self.mission_system, self.open_windows)

    def show_diary_dialog(self):
        from bases.dialogs import show_diary_dialog
        show_diary_dialog(self.root, self.diary_system, self.level_system,
                          self.open_windows)

    def show_tasks_dialog(self):
        from bases.dialogs import show_tasks_dialog
        show_tasks_dialog(self.root, self.task_manager, self.open_windows,
                          self.add_reminder_dialog, self.add_recurring_reminder_dialog)

    def show_settings_dialog(self):
        from bases.dialogs import show_settings_dialog
        show_settings_dialog(self.root, self.config, self.avatar_window,
                             self.startup_manager, self.save_config, self.open_windows)

    def show_about_dialog(self):
        from bases.dialogs import show_about_dialog
        show_about_dialog(self.root, self.app_name, self.version, self.level_system,
                          self.diary_system, self.mission_system, self.data_dir,
                          getattr(sys, 'frozen', False), self.open_windows)

    def add_reminder_dialog(self):
        """Mostrar diálogo para agregar recordatorio"""
        window_id = "add_reminder"
        
        if window_id in self.open_windows:
            try:
                self.open_windows[window_id].focus_force()
                self.open_windows[window_id].lift()
                return
            except:
                del self.open_windows[window_id]
        
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("Agregar Recordatorio")
            dialog.geometry("450x450")
            
            self.open_windows[window_id] = dialog
            
            dialog.attributes('-topmost', True)
            dialog.focus_force()
            
            dialog.update_idletasks()
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (dialog.winfo_screenwidth() // 2) - (width // 2)
            y = (dialog.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f'{width}x{height}+{x}+{y}')
            
            main_frame = ttk.Frame(dialog)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            # Fecha
            ttk.Label(main_frame, text="Fecha (YYYY-MM-DD):").pack(anchor=tk.W, pady=(0, 5))
            date_entry = ttk.Entry(main_frame, width=20)
            date_entry.pack(fill=tk.X, pady=(0, 10))
            date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            
            # Hora
            ttk.Label(main_frame, text="Hora (HH:MM):").pack(anchor=tk.W, pady=(0, 5))
            time_entry = ttk.Entry(main_frame, width=10)
            time_entry.pack(fill=tk.X, pady=(0, 10))
            time_entry.insert(0, (datetime.now() + timedelta(hours=1)).strftime("%H:%M"))
            
            # Mensaje
            ttk.Label(main_frame, text="Mensaje del recordatorio:").pack(anchor=tk.W, pady=(0, 5))
            message_entry = tk.Text(main_frame, height=4, width=30)
            message_entry.pack(fill=tk.X, pady=(0, 10))
            message_entry.insert("1.0", "Recordatorio de Ania ☕")
            
            # Repetición
            repetition_frame = ttk.Frame(main_frame)
            repetition_frame.pack(fill=tk.X, pady=(10, 10))
            
            ttk.Label(repetition_frame, text="Repetir:").pack(side=tk.LEFT, padx=(0, 10))
            
            repeat_var = tk.StringVar(value="none")
            repeat_options = [
                ("No repetir", "none"),
                ("Todos los días", "daily"),
                ("Lunes a Viernes", "weekdays"),
                ("Sábado y Domingo", "weekends"),
                ("Lunes, Miércoles, Viernes", "mon,wed,fri"),
                ("Días 1 y 15 del mes", "1,15")
            ]
            
            repeat_combo = ttk.Combobox(repetition_frame, 
                                       textvariable=repeat_var,
                                       values=[opt[0] for opt in repeat_options],
                                       state="readonly",
                                       width=25)
            repeat_combo.pack(side=tk.LEFT)
            
            # Mapear nombres a valores
            repeat_mapping = {opt[0]: opt[1] for opt in repeat_options}
            
            def add_task():
                fecha = date_entry.get().strip()
                hora = time_entry.get().strip()
                mensaje = message_entry.get("1.0", tk.END).strip()
                repeat_display = repeat_var.get()
                repeat_pattern = repeat_mapping.get(repeat_display, "none")
                
                if not fecha or not hora or not mensaje:
                    messagebox.showwarning("Advertencia", "Por favor completa todos los campos.")
                    return
                
                try:
                    datetime_str = f"{fecha} {hora}"
                    # Validar formato
                    datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
                    
                    if hasattr(self.task_manager, 'add_task'):
                        if repeat_pattern != "none":
                            self.task_manager.add_task(datetime_str, mensaje, repeat_pattern)
                            self.show_message(f"✅ Recordatorio recurrente agregado ({repeat_display})", 3000)
                        else:
                            self.task_manager.add_task(datetime_str, mensaje)
                            self.show_message(f"✅ Recordatorio programado para {datetime_str}", 3000)
                    
                    self.gain_experience(10, "productivity", "Recordatorio agregado")
                    
                    dialog.destroy()
                    
                except ValueError:
                    messagebox.showerror("Error", "Formato de fecha u hora incorrecto. Usa YYYY-MM-DD y HH:MM")
            
            # Botones
            buttons_frame = ttk.Frame(main_frame)
            buttons_frame.pack(fill=tk.X, pady=(10, 0))
            
            ttk.Button(buttons_frame, text="💾 Agregar", 
                      command=add_task).pack(side=tk.LEFT, padx=5)
            ttk.Button(buttons_frame, text="❌ Cancelar", 
                      command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
            
            def on_closing():
                if window_id in self.open_windows:
                    del self.open_windows[window_id]
                try:
                    dialog.destroy()
                except:
                    pass
            
            dialog.protocol("WM_DELETE_WINDOW", on_closing)
            
        except Exception as e:
            self.logger.error(f"Error en diálogo de recordatorio: {e}")
            traceback.print_exc()
            if window_id in self.open_windows:
                del self.open_windows[window_id]
    
    def add_recurring_reminder_dialog(self):
        """Diálogo para recordatorios recurrentes avanzados"""
        window_id = "add_recurring_reminder"
        
        if window_id in self.open_windows:
            try:
                self.open_windows[window_id].focus_force()
                self.open_windows[window_id].lift()
                return
            except:
                del self.open_windows[window_id]
        
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("Agregar Recordatorio Recurrente")
            dialog.geometry("500x550")
            
            self.open_windows[window_id] = dialog
            
            dialog.attributes('-topmost', True)
            dialog.focus_force()
            
            # Centrar ventana
            dialog.update_idletasks()
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (dialog.winfo_screenwidth() // 2) - (width // 2)
            y = (dialog.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f'{width}x{height}+{x}+{y}')
            
            main_frame = ttk.Frame(dialog)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            # Hora
            ttk.Label(main_frame, text="Hora (HH:MM):").pack(anchor=tk.W, pady=(0, 5))
            time_entry = ttk.Entry(main_frame, width=10)
            time_entry.pack(fill=tk.X, pady=(0, 10))
            time_entry.insert(0, "09:00")
            
            # Mensaje
            ttk.Label(main_frame, text="Mensaje:").pack(anchor=tk.W, pady=(0, 5))
            message_entry = tk.Text(main_frame, height=3, width=30)
            message_entry.pack(fill=tk.X, pady=(0, 10))
            message_entry.insert("1.0", "Recordatorio de Ania ☕")
            
            # Días de la semana
            days_frame = ttk.LabelFrame(main_frame, text="Días de la semana")
            days_frame.pack(fill=tk.X, pady=(0, 10))
            
            days_vars = {}
            days_list = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
            days_english = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
            
            days_container = ttk.Frame(days_frame)
            days_container.pack(fill=tk.X, padx=10, pady=5)
            
            for i, day in enumerate(days_list):
                var = tk.BooleanVar(value=(i < 5))  # Por defecto L-V
                days_vars[days_english[i]] = var
                cb = ttk.Checkbutton(days_container, text=day, variable=var)
                cb.grid(row=i//4, column=i%4, sticky="w", padx=5, pady=2)
            
            # Días del mes
            month_frame = ttk.LabelFrame(main_frame, text="Días específicos del mes (opcional)")
            month_frame.pack(fill=tk.X, pady=(0, 10))
            
            ttk.Label(month_frame, text="Días (separados por comas, ej: 1,15,30):").pack(anchor=tk.W, padx=10, pady=(5,0))
            days_month_entry = ttk.Entry(month_frame, width=20)
            days_month_entry.pack(fill=tk.X, padx=10, pady=(0,5))
            
            # Fecha de inicio
            start_frame = ttk.Frame(main_frame)
            start_frame.pack(fill=tk.X, pady=(0, 10))
            
            ttk.Label(start_frame, text="Comenzar desde:").pack(side=tk.LEFT, padx=(0, 10))
            start_date_entry = ttk.Entry(start_frame, width=12)
            start_date_entry.pack(side=tk.LEFT)
            start_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            
            def add_recurring_task():
                hora = time_entry.get().strip()
                mensaje = message_entry.get("1.0", tk.END).strip()
                start_date = start_date_entry.get().strip()
                
                if not hora or not mensaje:
                    messagebox.showwarning("Advertencia", "Por favor completa hora y mensaje.")
                    return
                
                try:
                    # Validar hora
                    datetime.strptime(hora, "%H:%M")
                    
                    # Obtener días seleccionados
                    selected_days = [day for day, var in days_vars.items() if var.get()]
                    
                    # Obtener días del mes
                    month_days_str = days_month_entry.get().strip()
                    month_days = []
                    if month_days_str:
                        try:
                            month_days = [int(d.strip()) for d in month_days_str.split(",") if d.strip().isdigit()]
                            month_days = [d for d in month_days if 1 <= d <= 31]
                        except:
                            messagebox.showwarning("Advertencia", "Días del mes inválidos. Usa números separados por comas.")
                            return
                    
                    # Si no hay días seleccionados, hacer diario
                    if not selected_days and not month_days:
                        selected_days = "all"
                    
                    # Verificar si el TaskManager tiene el método add_recurring_task
                    if hasattr(self.task_manager, 'add_recurring_task'):
                        # Agregar tarea
                        self.task_manager.add_recurring_task(
                            time_str=hora,
                            message=mensaje,
                            days_of_week=selected_days if selected_days != "all" else "all",
                            days_of_month=month_days if month_days else None,
                            start_date=start_date if start_date else None
                        )
                        
                        self.gain_experience(15, "productivity", "Recordatorio recurrente agregado")
                        self.show_message(f"✅ Recordatorio recurrente agregado: {hora}", 3000)
                        
                        dialog.destroy()
                    else:
                        messagebox.showinfo("Información", "El sistema de recordatorios recurrentes no está disponible en esta versión.")
                        
                except ValueError:
                    messagebox.showerror("Error", "Formato de hora incorrecto. Usa HH:MM")
            
            # Botones
            buttons_frame = ttk.Frame(main_frame)
            buttons_frame.pack(fill=tk.X, pady=(10, 0))
            
            ttk.Button(buttons_frame, text="💾 Agregar", 
                      command=add_recurring_task).pack(side=tk.LEFT, padx=5)
            ttk.Button(buttons_frame, text="❌ Cancelar", 
                      command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
            
            def on_closing():
                if window_id in self.open_windows:
                    del self.open_windows[window_id]
                try:
                    dialog.destroy()
                except:
                    pass
            
            dialog.protocol("WM_DELETE_WINDOW", on_closing)
            
        except Exception as e:
            self.logger.error(f"Error en diálogo de recordatorio recurrente: {e}")
            traceback.print_exc()
            if window_id in self.open_windows:
                del self.open_windows[window_id]


    def editar_mensajes_programados(self):
        """Mostrar diálogo para editar mensajes programados"""
        window_id = "editar_mensajes"
        
        if window_id in self.open_windows:
            try:
                self.open_windows[window_id].focus_force()
                self.open_windows[window_id].lift()
                return
            except:
                del self.open_windows[window_id]
        
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("Editar Mensajes Programados")
            dialog.geometry("700x600")
            
            self.open_windows[window_id] = dialog
            
            dialog.attributes('-topmost', True)
            dialog.focus_force()
            
            dialog.update_idletasks()
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (dialog.winfo_screenwidth() // 2) - (width // 2)
            y = (dialog.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f'{width}x{height}+{x}+{y}')
            
            # Notebook con pestañas
            notebook = ttk.Notebook(dialog)
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Cargar mensajes actuales
            mensajes = self.mensajes_programados
            
            # Pestaña de Saludos Temporales
            saludos_frame = ttk.Frame(notebook)
            notebook.add(saludos_frame, text="👋 Saludos")
            
            saludos_text = scrolledtext.ScrolledText(saludos_frame, 
                                                   height=15, 
                                                   wrap=tk.WORD,
                                                   font=("Arial", 10))
            saludos_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            saludos_text.insert("1.0", json.dumps(mensajes.get("saludos_temporales", []), 
                                                indent=2, ensure_ascii=False))
            
            # Pestaña de Recordatorios de Salud
            salud_frame = ttk.Frame(notebook)
            notebook.add(salud_frame, text="💧 Salud")
            
            salud_text = scrolledtext.ScrolledText(salud_frame, 
                                                 height=15, 
                                                 wrap=tk.WORD,
                                                 font=("Arial", 10))
            salud_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            salud_text.insert("1.0", json.dumps(mensajes.get("recordatorios_salud", []), 
                                              indent=2, ensure_ascii=False))
            
            # Pestaña de Momentos Especiales
            especiales_frame = ttk.Frame(notebook)
            notebook.add(especiales_frame, text="🎉 Especiales")
            
            especiales_text = scrolledtext.ScrolledText(especiales_frame, 
                                                      height=15, 
                                                      wrap=tk.WORD,
                                                      font=("Arial", 10))
            especiales_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            especiales_text.insert("1.0", json.dumps(mensajes.get("momentos_especiales", []), 
                                                   indent=2, ensure_ascii=False))
            
            def guardar_cambios():
                try:
                    # Obtener datos de cada pestaña
                    nuevos_saludos = json.loads(saludos_text.get("1.0", tk.END).strip())
                    nueva_salud = json.loads(salud_text.get("1.0", tk.END).strip())
                    nuevos_especiales = json.loads(especiales_text.get("1.0", tk.END).strip())
                    
                    # Actualizar mensajes
                    self.mensajes_programados["saludos_temporales"] = nuevos_saludos
                    self.mensajes_programados["recordatorios_salud"] = nueva_salud
                    self.mensajes_programados["momentos_especiales"] = nuevos_especiales
                    
                    # Guardar en archivo
                    with open(self.mensajes_file, 'w', encoding='utf-8') as f:
                        json.dump(self.mensajes_programados, f, indent=2, ensure_ascii=False)
                    
                    self.gain_experience(20, "personalization", "Mensajes programados editados")
                    self.show_message("✅ Mensajes actualizados. *toma notas*", 3000)
                    
                    dialog.destroy()
                    
                except json.JSONDecodeError as e:
                    messagebox.showerror("Error de JSON", f"Formato JSON incorrecto:\n{e}")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudieron guardar los cambios:\n{e}")
            
            def restaurar_default():
                if messagebox.askyesno("Confirmar", 
                                      "¿Restaurar mensajes por defecto?\nSe perderán los cambios actuales."):
                    self.mensajes_programados = self.crear_mensajes_por_defecto()
                    self.show_message("🔄 Mensajes restaurados a valores por defecto", 3000)
                    dialog.destroy()
            
            # Botones
            buttons_frame = ttk.Frame(dialog)
            buttons_frame.pack(fill=tk.X, padx=10, pady=10)
            
            ttk.Button(buttons_frame, text="💾 Guardar Cambios", 
                      command=guardar_cambios).pack(side=tk.LEFT, padx=5)
            ttk.Button(buttons_frame, text="🔄 Restaurar Default", 
                      command=restaurar_default).pack(side=tk.LEFT, padx=5)
            ttk.Button(buttons_frame, text="❌ Cancelar", 
                      command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
            
            def on_closing():
                if window_id in self.open_windows:
                    del self.open_windows[window_id]
                try:
                    dialog.destroy()
                except:
                    pass
            
            dialog.protocol("WM_DELETE_WINDOW", on_closing)
            
        except Exception as e:
            self.logger.error(f"Error editando mensajes: {e}")
            traceback.print_exc()
            if window_id in self.open_windows:
                del self.open_windows[window_id]
    
    def probar_sonido(self):
        """Probar el sonido de notificación"""
        self.play_notification_sound()
        self.show_message("🔊 Probando sonido... ¡Pss! *como un slime feliz*", 2000)
        self.gain_experience(5, "personalization", "Sonido probado")


    def show_behaviors_menu(self):
        """Mostrar menú de comportamientos del avatar"""
        try:
            if not self.avatar_window:
                return
            
            self.gain_experience(2, "interaction", "Menú de comportamientos abierto")
            
            menu = Menu(self.root, tearoff=0)
            menu.add_command(label="🚶 Caminar aleatoriamente", 
                           command=lambda: self.start_wandering())
            menu.add_command(label="🛑 Detener movimiento", 
                           command=lambda: self.stop_wandering())
            menu.add_command(label="💤 Dormir/Despertar", 
                           command=lambda: self.toggle_sleep())
            menu.add_command(label="🔄 Saltar", 
                           command=lambda: self.make_avatar_jump())
            menu.add_command(label="💃 Bailar", 
                           command=lambda: self.make_avatar_dance())
            menu.add_separator()
            
            if hasattr(self.video_manager, 'play_behavior'):
                menu.add_command(label="🎬 Video: Bailar", 
                               command=lambda: self.video_manager.play_behavior("dance", 5))
                menu.add_command(label="🎬 Video: Caminar", 
                               command=lambda: self.video_manager.play_behavior("walk", 5))
                menu.add_command(label="🎬 Video: Trabajar", 
                               command=lambda: self.video_manager.play_behavior("work", 5))
                menu.add_command(label="🎬 Video Aleatorio", 
                               command=lambda: self.video_manager.play_random(5))
            
            try:
                x, y = self.avatar_window.get_position()
                menu.tk_popup(x + 50, y + 50)
            except:
                menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())
        except Exception as e:
            self.logger.error(f"Error en show_behaviors_menu: {e}")
            traceback.print_exc()
    
    def hide_avatar(self):
        """Ocultar el avatar"""
        if self.avatar_window:
            self.avatar_window.hide()
            self.show_message("Me escondo... pero seguiré vigilando 👀", 2000)
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content="Avatar ocultado por el usuario",
                    category="system",
                    mood="neutral",
                    tags=["avatar", "hidden"]
                )
    
    def show_avatar(self):
        """Mostrar el avatar"""
        if self.avatar_window:
            self.avatar_window.show()
            self.show_message("¡Aquí estoy otra vez! 😊 *sorbo de café*", 2000)
            self.gain_experience(5, "interaction", "Avatar mostrado")
    
    def start_wandering(self):
        """Hacer que el avatar camine aleatoriamente"""
        if self.avatar_window:
            self.avatar_window.start_wandering()
            self.show_message("¡A caminar! 🚶‍♂️ Como explorando los terrenos de la Academia Eden...", 2000)
            
            self.gain_experience(8, "entertainment", "Avatar caminando aleatoriamente")
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content="Avatar comenzó a caminar aleatoriamente",
                    category="entertainment",
                    mood="playful",
                    tags=["wandering", "behavior"]
                )
    
    def stop_wandering(self):
        """Detener el movimiento del avatar"""
        if self.avatar_window:
            self.avatar_window.stop_wandering()
            self.show_message("Descansando... 💤 Perfecto para un café y manga", 2000)
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content="Avatar dejó de caminar aleatoriamente",
                    category="system",
                    mood="calm",
                    tags=["wandering", "stopped"]
                )
    
    def toggle_sleep(self):
        """Alternar estado de sueño del avatar"""
        if self.avatar_window:
            if self.avatar_window.toggle_sleep():
                self.show_message("Zzzz... 💤 Soñando con isekais y panaderías mágicas...", 2000)
                
                if hasattr(self.diary_system, 'add_diary_entry'):
                    self.diary_system.add_diary_entry(
                        content="Avatar entró en modo sueño",
                        category="system",
                        mood="sleepy",
                        tags=["sleep", "behavior"]
                    )
            else:
                self.show_message("¡Buen día! ☀️ *estira como un slime* ¿Café? ¿Anime? ¿Ambos?", 2000)
                
                self.gain_experience(5, "interaction", "Avatar despertado")
                
                if hasattr(self.diary_system, 'add_diary_entry'):
                    self.diary_system.add_diary_entry(
                        content="Avatar despertó del modo sueño",
                        category="system",
                        mood="energetic",
                        tags=["wake_up", "behavior"]
                    )
    
    def make_avatar_jump(self):
        """Hacer que el avatar salte"""
        if self.avatar_window:
            self.avatar_window.jump()
            self.show_message("¡Yupi! 🎉 ¡Salto de felicidad! Como cuando sale una nueva temporada de Tensei Slime", 2000)
            
            self.gain_experience(3, "entertainment", "Avatar saltando")
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content="Avatar saltó de felicidad",
                    category="entertainment",
                    mood="excited",
                    tags=["jump", "behavior"]
                )
    
    def make_avatar_dance(self):
        """Hacer que el avatar baile"""
        if self.avatar_window:
            self.avatar_window.dance()
            self.show_message("¡A bailar! 💃 Con ritmo de opening de anime y pasos de zombie... ¡mezcla única!", 2000)
            
            self.gain_experience(5, "entertainment", "Avatar bailando")
            
            if hasattr(self.diary_system, 'add_diary_entry'):
                self.diary_system.add_diary_entry(
                    content="Avatar bailó al ritmo de anime",
                    category="entertainment",
                    mood="happy",
                    tags=["dance", "behavior"]
                )
    
    # ==================== MÉTODO MODIFICADO: quit_app ====================
    def quit_app(self):
        """Cerrar la aplicación correctamente"""
        self.logger.info("👋 Cerrando aplicación... ¡Hasta la próxima aventura!")
        
        stats = self.level_system.get_statistics()
        farewell_messages = {
            1: "¡Nos vemos! Recién empezamos, pero prometo crecer para la próxima. ☕",
            10: "¡Hasta luego, maestro del café! Que tu próxima taza sea perfecta. ✨",
            25: "¡Adiós, compañero isekai! Hasta la próxima temporada... digo, sesión. 🎌",
            50: "¡Hasta la próxima, leyenda! Sobrevivimos otro día juntos. 🧟",
        }
        
        message = farewell_messages.get(stats.get("level", 1), 
                                       "¡Nos vemos! ☕🎌\nRecuerda: 'Pan, café y anime'\nY sonríe, mañana será bonito ✨")
        
        self.show_message(message, 3000)
        time.sleep(3)
        
        self.running = False
        
        # Detener sistema de misiones
        if hasattr(self, 'mission_system') and self.mission_system:
            self.mission_system.stop()
        
        if hasattr(self.diary_system, 'add_diary_entry'):
            self.diary_system.add_diary_entry(
                content="Aplicación cerrada. ¡Hasta la próxima!",
                category="system",
                mood="neutral",
                tags=["shutdown", "goodbye"]
            )
        
        if hasattr(self.level_system, 'save_profile'):
            self.level_system.save_profile()
        if hasattr(self.diary_system, 'save_all'):
            self.diary_system.save_all()
        
        try:
            pygame.mixer.stop()
            pygame.mixer.quit()
        except:
            pass
        
        if hasattr(self, 'video_manager'):
            if hasattr(self.video_manager, 'stop'):
                self.video_manager.stop()
        
        if hasattr(self, 'chat_window') and self.chat_window:
            try:
                self.chat_window.close_window()
            except:
                pass
        
        for window_id, window in list(self.open_windows.items()):
            try:
                window.destroy()
            except:
                pass
        self.open_windows.clear()
        
        if self.avatar_window:
            try:
                self.avatar_window.destroy()
            except:
                pass
        
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
        
        self.logger.info("✅ Aplicación cerrada correctamente")
        self.logger.info(f"📊 Sesión finalizada - Nivel {stats.get('level', 1)} | {stats.get('total_experience', 0):,} XP total")
        self.logger.info(f"📁 Datos guardados en: {self.data_dir}")
                # Detener sistemas avanzados
        if hasattr(self, 'emotional_persistence') and self.emotional_persistence:
            try:
                self.emotional_persistence.stop()
                self.logger.info("✅ Persistencia emocional detenida")
            except:
                pass
        
        if hasattr(self, 'reinforcement_learning') and self.reinforcement_learning:
            try:
                self.reinforcement_learning.save_all()
                self.logger.info("✅ Aprendizaje guardado")
            except:
                pass
        
        if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
            try:
                self.agent_visualizer.hide()
                self.logger.info("✅ Visualizador cerrado")
            except:
                pass
        sys.exit(0)


    def run(self):
        """Ejecutar la aplicación principal"""
        self.logger.info("=" * 60)
        self.logger.info(f"ASISTENTE ANIA PORTABLE v{self.version}")
        self.logger.info("=" * 60)
        
        def handle_exception(exc_type, exc_value, exc_traceback):
            if issubclass(exc_type, KeyboardInterrupt):
                sys.__excepthook__(exc_type, exc_value, exc_traceback)
                return
            
            self.logger.error(f"\n❌ EXCEPCIÓN NO CAPTURADA:")
            self.logger.info(f"   Tipo: {exc_type.__name__}")
            self.logger.info(f"   Mensaje: {exc_value}")
            
            if self.avatar_window:
                try:
                    self.avatar_window.show_message("⚠️ Error interno, revisa la consola", 5000)
                except:
                    pass
            
            error_log = self.data_dir / "error_log.txt"
            try:
                with open(error_log, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'='*60}\n")
                    f.write(f"Error: {datetime.now()}\n")
                    f.write(f"Tipo: {exc_type.__name__}\n")
                    f.write(f"Mensaje: {exc_value}\n")
                    traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
            except:
                pass
            
            traceback.print_exception(exc_type, exc_value, exc_traceback)
            self.logger.info("✅ La aplicación continuará ejecutándose...")
        
        sys.excepthook = handle_exception
        
        stats = self.level_system.get_statistics()
        self.logger.info(f"✨ Ania - {stats.get('title', 'Ania Principiante')}")
        self.logger.info(f"   📊 Nivel {stats.get('level', 1)} | {stats.get('experience', 0):,} XP")
        self.logger.info(f"   📁 Datos guardados en: {self.data_dir}")
        self.logger.info(f"   🔧 Modo: {'PORTABLE ✅' if IS_PORTABLE else 'Desarrollo'}")
        self.logger.info("-" * 60)
        
        # Información sobre el sistema de misiones
        if self.mission_system:
            mood_info = self.mission_system.get_mood_display_info()
            self.logger.info(f"   🎭 Estado de ánimo: {mood_info['state'].capitalize()} {mood_info['emoji']}")
            
            mission_stats = self.mission_system.get_statistics()
            mission_data = mission_stats.get('missions', {})
            self.logger.info(f"   🎯 Misiones completadas: {mission_data.get('total_completed', 0)}")
        
        self.logger.info("💡 Instrucciones: Haz clic DERECHO en el avatar para ver el menú")
        self.logger.info("   ¡Nuevo sistema de misiones y estados de ánimo activado!")
        self.logger.info(f"   🔊 Sonido: {'✅ Cargado' if self.notification_sound else '❌ No disponible'}")
        self.logger.info("   📁 Datos portables: Activado (guarda en carpeta 'data')")
        self.logger.info("   🎯 Sistema de misiones: Diarias, semanales, especiales y secretas")
        
        reminder_thread = threading.Thread(target=self.schedule_checker, daemon=True)
        reminder_thread.start()
        
        self.logger.info("✅ Aplicación ejecutándose... *sorbo de café*")
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.logger.info("\n⏹️  Interrupción recibida, cerrando aplicación...")
            self.quit_app()
        except Exception as e:
            self.logger.error(f"❌ Error en mainloop: {e}")
            traceback.print_exc()
            self.quit_app()

    # ==================== MÉTODO MODIFICADO: quit_app ====================
    def quit_app(self):
        """Cerrar la aplicación correctamente"""
        self.logger.info("👋 Cerrando aplicación... ¡Hasta la próxima aventura!")
        
        stats = self.level_system.get_statistics()
        farewell_messages = {
            1: "¡Nos vemos! Recién empezamos, pero prometo crecer para la próxima. ☕",
            10: "¡Hasta luego, maestro del café! Que tu próxima taza sea perfecta. ✨",
            25: "¡Adiós, compañero isekai! Hasta la próxima temporada... digo, sesión. 🎌",
            50: "¡Hasta la próxima, leyenda! Sobrevivimos otro día juntos. 🧟",
        }
        
        message = farewell_messages.get(stats.get("level", 1), 
                                       "¡Nos vemos! ☕🎌\nRecuerda: 'Pan, café y anime'\nY sonríe, mañana será bonito ✨")
        
        self.show_message(message, 3000)
        time.sleep(3)
        
        self.running = False
        
        # Detener sistema de misiones
        if hasattr(self, 'mission_system') and self.mission_system:
            self.mission_system.stop()
        
        if hasattr(self.diary_system, 'add_diary_entry'):
            self.diary_system.add_diary_entry(
                content="Aplicación cerrada. ¡Hasta la próxima!",
                category="system",
                mood="neutral",
                tags=["shutdown", "goodbye"]
            )
        
        if hasattr(self.level_system, 'save_profile'):
            self.level_system.save_profile()
        if hasattr(self.diary_system, 'save_all'):
            self.diary_system.save_all()
        
        try:
            pygame.mixer.stop()
            pygame.mixer.quit()
        except:
            pass
        
        if hasattr(self, 'video_manager'):
            if hasattr(self.video_manager, 'stop'):
                self.video_manager.stop()
        
        if hasattr(self, 'chat_window') and self.chat_window:
            try:
                self.chat_window.close_window()
            except:
                pass
        
        for window_id, window in list(self.open_windows.items()):
            try:
                window.destroy()
            except:
                pass
        self.open_windows.clear()
        
        if self.avatar_window:
            try:
                self.avatar_window.destroy()
            except:
                pass
        
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
        
        self.logger.info("✅ Aplicación cerrada correctamente")
        self.logger.info(f"📊 Sesión finalizada - Nivel {stats.get('level', 1)} | {stats.get('total_experience', 0):,} XP total")
        self.logger.info(f"📁 Datos guardados en: {self.data_dir}")
                # Detener sistemas avanzados
        if hasattr(self, 'emotional_persistence') and self.emotional_persistence:
            try:
                self.emotional_persistence.stop()
                self.logger.info("✅ Persistencia emocional detenida")
            except:
                pass
        
        if hasattr(self, 'reinforcement_learning') and self.reinforcement_learning:
            try:
                self.reinforcement_learning.save_all()
                self.logger.info("✅ Aprendizaje guardado")
            except:
                pass
        
        if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
            try:
                self.agent_visualizer.hide()
                self.logger.info("✅ Visualizador cerrado")
            except:
                pass
        sys.exit(0)

def main():
    """Función principal"""
    print("✨ Iniciando Asistente Ania Portable")
    print("🔧 Versión 6.0 - Características implementadas:")
    print("   - ✅ SISTEMA PORTABLE COMPLETO")
    print("   - Chat inteligente con personalidad Ania")
    
    try:
        app = DesktopAssistant()
        app.run()
    except Exception as e:
        error_msg = f"❌ Error al iniciar la aplicación: {str(e)}"
        print(error_msg)
        traceback.print_exc()
        try:
            tk.Tk().withdraw()
            messagebox.showerror("Error Crítico", error_msg)
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()