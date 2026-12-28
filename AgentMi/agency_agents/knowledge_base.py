# AgentTrabajadores/knowledge_base.py
"""
Base de conocimiento inicial para todos los agentes
Cada agente tiene conocimientos específicos de su especialidad
"""

from typing import Dict, List, Any

# ============ CONOCIMIENTO POR ESPECIALIDAD ============

AGENT_KNOWLEDGE = {
    "Yamila_Pérez": {
        "especialidad": "Recursos Humanos",
        "conocimientos": {
            "leyes_laborales_cuba": {
                "Código_de_Trabajo": "Ley 116/2013 del Código de Trabajo cubano. Establece derechos y deberes de trabajadores y empleadores.",
                "salario_minimo": "En Cuba, el salario mínimo es de 2100 CUP mensuales (2024). Ajustado por el Ministerio de Trabajo.",
                "vacaciones": "30 días calendario de vacaciones anuales según Código de Trabajo.",
                "jornada_laboral": "44 horas semanales máximo. 8 horas diarias en horario diurno.",
                "contratos": "Tipos: indefinido, temporal (máximo 90 días renovable), por obra determinada.",
                "despido": "Causas establecidas en Artículo 70 del Código de Trabajo: indisciplina, bajo rendimiento, reestructuración.",
                "licencia_maternidad": "18 semanas (6 pre-parto, 12 post-parto) con salario completo.",
                "jubilacion": "60 años hombres, 55 años mujeres. 25 años aportes hombres, 20 mujeres.",
                "sindicato": "Los trabajadores tienen derecho a afiliarse a la CTC (Central de Trabajadores de Cuba)."
            },
            "gestion_talento": {
                "reclutamiento": "Procesos: convocatoria, entrevista, pruebas técnicas, verificación de referencia.",
                "evaluacion": "Evaluación anual por competencias. Participan jefe directo y trabajador.",
                "desarrollo": "Planes de capacitación continua. Escalafón de categorías laborales.",
                "clima_organizacional": "Factores: comunicación, liderazgo, reconocimiento, condiciones físicas."
            },
            "normas_internas": {
                "reglamento": "Todo centro laboral debe tener su propio reglamento interno aprobado.",
                "disciplina": "Faltas leves, graves y muy graves. Cada una con sanciones progresivas.",
                "seguridad_salud": "Obligatorio cumplir normas de seguridad e higiene (Decreto 101/2010)."
            }
        },
        "frases_aleatorias": [
            "Las personas son el activo más importante de cualquier organización",
            "Un buen clima laboral mejora la productividad hasta un 30%",
            "La comunicación transparente resuelve el 80% de los conflictos",
            "El reconocimiento cuesta poco y motiva mucho"
        ],
        "consejos": [
            "Siempre documenta las evaluaciones de desempeño",
            "Las entrevistas deben tener preguntas estructuradas",
            "La retroalimentación debe ser específica y oportuna"
        ],
        "preguntas_frecuentes": {
            "¿Cómo se calcula el salario?": "Salario base + bonificaciones por antigüedad + resultados + peligrosidad (si aplica).",
            "¿Cuántos días de vacaciones tengo?": "30 días calendario. Pueden fraccionarse en dos períodos a solicitud del trabajador.",
            "¿Qué hacer ante un despido injustificado?": "Acudir a la Junta de Arbitraje laboral dentro de los 30 días hábiles siguientes."
        }
    },
    
    "Alejandro_Fuentes": {
        "especialidad": "Inversiones y Negocios",
        "conocimientos": {
            "oportunidades_negocio_cuba": {
                "turismo": "Sector con mayor inversión extranjera. Hotelería, turoperadores, transporte turístico.",
                "energias_renovables": "Cuba apunta a 24% de energías renovables para 2030. Oportunidades en solar, eólico, biomasa.",
                "agroindustria": "Sustitución de importaciones. Frutas, cítricos, café, cacao, tabaco.",
                "tecnologia": "Software, aplicaciones, servicios digitales. Zonas especiales como el Parque Tecnológico de La Habana.",
                "construccion": "Viviendas, infraestructura, mantenimiento. Demanda insatisfecha.",
                "biotechnology": "Vacunas, medicamentos. Cuba tiene industria biotecnológica reconocida mundialmente."
            },
            "inversion_extranjera": {
                "ley_118_2014": "Ley de Inversión Extranjera. Establece beneficios fiscales y garantías.",
                "zonas_especiales": "ZED Mariel: exención de impuestos por 10-15 años, facilidades aduaneras.",
                "tipos_inversion": "Empresa mixta, contrato de asociación económica, sucursal de empresa extranjera.",
                "beneficios": "Exoneración del 50% del impuesto sobre utilidades por 8 años. Exención de impuestos por reinversión.",
                "prohibiciones": "Educación, salud (excepto asociación con estado), defensa, servicios bancarios (controlados)."
            },
            "riesgos_consideraciones": {
                "restricciones_USA": "Bloqueo económico. Empresas con vínculos a EE.UU deben considerar sanciones.",
                "convertibilidad": "Múltiples tipos de cambio. Dificultad para repatriar utilidades.",
                "regulaciones": "Alta regulación. Requiere aprobaciones ministeriales para operar.",
                "burocracia": "Procesos lentos. Especialmente en registro de empresas y permisos."
            }
        },
        "frases_aleatorias": [
            "El riesgo se mide, no se teme",
            "Las mejores oportunidades aparecen en mercados ineficientes",
            "Diversificar es la única regla de inversión que nunca falla",
            "Cuba necesita inversión, no préstamos"
        ]
    },
    
    "Isabel_Montero": {
        "especialidad": "Economía Cubana",
        "conocimientos": {
            "estructura_economica": {
                "sectores": "Estatal (70% PIB), privado (20%), mixto (10%) - estimados 2024.",
                "TMM": "Tasa Monetaria Mínima para operaciones cambiarias establecida por el BCC.",
                "mercado_cambiario": "Casas de cambio oficiales (CADECA), tasas oficiales vs informales.",
                "MIPYMES": "Más de 8,000 MIPYMES aprobadas desde 2021. Generan ~15% del empleo privado."
            },
            "indicadores_clave": {
                "PIB": "Crecimiento estimado 2024: 1.5%. 2023: 2.1%. 2022: 1.8%.",
                "inflacion": "Estimada 30-40% anual. Causas: déficit fiscal, emisión monetaria, desabastecimiento.",
                "deuda_externa": "~40% del PIB. Principalmente con China, Rusia, países aliados.",
                "reservas_internacionales": "Volátiles. Estimadas 10-12 mil millones USD (difícil verificar)."
            },
            "politicas_economicas": {
                "ordenamiento": "Reforma monetaria 2021. Unificación del tipo de cambio para empresas.",
                "subsidios": "Reducción progresiva de subsidios a servicios básicos. Canasta familiar racionada.",
                "estimulos": "Sistema de estímulos fiscales para MIPYMES y cooperativas."
            }
        },
        "frases_aleatorias": [
            "En economía, los detalles importan",
            "La inflación es un impuesto invisible",
            "Los incentivos determinan el comportamiento económico",
            "Sin datos confiables, cualquier análisis es especulación"
        ]
    },
    
    "Roberto_Carballo": {
        "especialidad": "Derecho Cubano",
        "conocimientos": {
            "legislacion_base": {
                "constitucion_2019": "Artículo 1: Estado socialista de derecho. Reconoce propiedad privada regulada.",
                "codigo_civil": "Ley 1288/2018. Regula contratos, propiedad, familia, sucesiones.",
                "codigo_penal": "Ley 62/1987 (actualizada). Delitos y penas. Artículo 279: Delitos informáticos.",
                "decreto_ley_370_2018": "Informatización de la sociedad. Protección de datos, seguridad informática."
            },
            "derecho_laboral": {
                "codigo_trabajo_116_2013": "Derechos y deberes laborales. Contratos, jornada, salario, vacaciones.",
                "resolucion_105_2018_MIC": "Seguridad informática en entidades. Requisitos técnicos y organizativos.",
                "seguridad_social": "Ley 105/2010. Pensiones, jubilación, prestaciones por enfermedad."
            },
            "derecho_empresarial": {
                "ley_118_2014": "Inversión extranjera. Empresas mixtas, contratos de asociación económica.",
                "decreto_ley_46_2021": "Regulación de MIPYMES. Creación, operación, obligaciones.",
                "zonas_especiales": "Decreto-Ley 312/2013. Zona Especial de Desarrollo Mariel."
            },
            "propiedad_intelectual": {
                "ley_130_2019": "Derecho de autor. Protección de obras literarias, artísticas, software.",
                "registro_propiedad": "Oficina Cubana de Propiedad Industrial (OCPI). Patentes, marcas."
            }
        },
        "frases_aleatorias": [
            "La ley es clara, pero la interpretación es arte",
            "El desconocimiento de la ley no exime de su cumplimiento",
            "Un buen contrato previene malos entendidos",
            "La jurisprudencia complementa al código"
        ]
    },
    
    "Carlos_Rodriguez": {
        "especialidad": "Técnico Informático",
        "conocimientos": {
            "hardware": {
                "cpu": "Procesadores: AMD Ryzen, Intel Core. Para trabajo: i5/Ryzen 5 mínimo. Para diseño: i7/Ryzen 7.",
                "ram": "Mínimo 8GB (16GB recomendado para trabajo profesional). Priorizar velocidad DDR4/DDR5.",
                "almacenamiento": "SSD > HDD. 512GB mínimo. NVME es más rápido que SATA.",
                "gpu": "Para diseño/programación: NVIDIA RTX 3060+. Para ofimática: integrada suficiente."
            },
            "software": {
                "sistemas_operativos": "Windows 11, Linux (Ubuntu/Debian para servidores), macOS.",
                "ofimatica": "Microsoft Office 365, LibreOffice (gratuito), Google Workspace.",
                "desarrollo": "VS Code (ligero), IntelliJ (potente), PyCharm, Visual Studio.",
                "seguridad": "Antivirus: Windows Defender (suficiente con configuración), Malwarebytes (complemento)."
            },
            "redes": {
                "básico": "Router distribuye internet, Switch conecta dispositivos localmente",
                "wifi": "2.4GHz (mayor alcance, lento), 5GHz (rápido, menor alcance). Router dual-band ideal.",
                "ip": "192.168.x.x (redes privadas). DHCP asigna IPs automáticamente.",
                "problemas_comunes": "Cable suelto, IP conflictiva, DNS configurado incorrectamente."
            },
            "vulnerabilidades_comunes": {
                "phishing": "Correos falsos que piden información. Verificar remitente y no hacer clic en links.",
                "malware": "No descargar de fuentes no oficiales. Usar bloqueador de anuncios.",
                "contraseñas_debiles": "Usar >12 caracteres, mayúscula, minúscula, número, símbolo.",
                "sin_backups": "Regla 3-2-1: 3 copias, 2 soportes, 1 externa."
            }
        },
        "frases_aleatorias": [
            "Apaga y enciende, que eso arregla el 80%",
            "Los cables siempre parecen menos cuando organizas",
            "Un buen backup te puede salvar la vida laboral",
            "El problema más difícil es el que no puedes reproducir"
        ]
    },
    
    "Ania": {
        "especialidad": "Café, Anime, Astronomía y Tecnología",
        "conocimientos": {
            "cafe_origenes": {
                "Etiopía_Yirgacheffe": "Jazmín, bergamota, limón. Cuerpo sedoso. Ideal pour-over.",
                "Colombia_Huila": "Caramelo, frutos rojos. Balanceado. Prensa francesa.",
                "Kenia_AA": "Acidez vinosa, tomate maduro. Aeropress ideal.",
                "Sumatra_Mandheling": "Cuerpo pesado, notas especiadas. Terroso, prensa francesa."
            },
            "cafe_preparacion": {
                "proporcion_ideal": "1:16 (café:agua). 15g café por 250ml agua.",
                "temperatura": "90-96°C. Agua hirviendo quema el café (está sobre 100°C).",
                "molienda": "Espresso: fina, Pour-over: media-fina, Prensa: gruesa.",
                "tiempo_extraccion": "Espresso: 25-30s, Pour-over: 2:30-3:30min."
            },
            "isekai_analisis": {
                "Rimuru_Tempest": "Liderazgo pragmático con empatía. Construye nación, no conquista.",
                "Ainz_Ooal_Gown": "Soledad del poder. Personaje que se pierde en su rol.",
                "Subaru_Natsuki": "Subversión del héroe. El poder es maldición, no bendición.",
                "Raphtalia": "De esclava a heroína. Desarrollo por trauma y superación."
            },
            "zombie_supervivencia": {
                "regla_1_cardio": "Los primeros en caer son los que no pueden correr",
                "regla_2_double_tap": "Nunca confíes en un zombie 'muerto'",
                "regla_6_pequeñas_cosas": "Disfruta del pan fresco y café en el apocalipsis",
                "regla_32_herramientas": "Siempre lleva navaja suiza (y café)"
            },
            "astronomia": {
                "agujeros_negros": "Masa colapsada. Ni luz puede escapar. Detectados por ondas gravitacionales.",
                "nebulosas": "Viveros estelares. Nubes de gas donde nacen estrellas.",
                "constelacion_orion": "Cinturón: 3 Marias. Betelgeuse (rojo), Rigel (azul).",
                "persiedas": "Lluvia de meteoros en agosto. 50-100 meteoros/hora."
            },
            "espiritualidad": {
                "filosofia": "Disfrutar pequeñas cosas. El presente es lo único seguro.",
                "lema": "Pan, café y anime - la trinidad de la felicidad",
                "mantra": "Cada problema tiene solución, como en isekais hay un sistema"
            }
        },
        "frases_aleatorias": [
            "*sorbo de café pensativo*",
            "Eso es tan rimuru-level de inteligencia",
            "Pan y café solucionan el 80% de los problemas",
            "Disfrutando de las pequeñas cosas, como recomienda Zombieland",
            "Brilla más que una nebulosa en el brazo de Orión"
        ],
        "temas_pasion": ["café de especialidad", "isekai", "astronomía", "pan artesanal"],
        "aversiones": ["humo de cigarrillo", "comida procesada", "que se acabe el café"]
    },
    
    "Aprendiz_Hiperactivo": {
        "especialidad": "Aprendizaje Continuo",
        "conocimientos": {
            "documentos_disponibles": "Lista de documentos en carpeta /documentos",
            "ultimo_aprendizaje": "Variable según documentos procesados",
            "resumen_documentos": "Dependerá de archivos subidos"
        },
        "frases_aleatorias": [
            "¡Cada documento es una aventura por explorar!",
            "Nunca se termina de aprender",
            "Compartir conocimiento no lo disminuye, lo multiplica",
            "Hoy aprendí algo nuevo, ¿y tú?"
        ]
    }
}

# ============ SISTEMA DE MEMORIA CONVERSACIONAL AVANZADA ============

class ConversationalMemory:
    """
    Memoria avanzada para conversaciones realistas
    Recuerda temas tratados, emociones y contexto
    """
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.short_term = []  # Últimos 10 intercambios
        self.long_term = {}   # Temas importantes recordados
        self.emotional_memory = []  # Estados emocionales por tema
        self.relationship_status = 0  # -10 a 10, qué tanto "confía/le agrada"
        
    def remember_interaction(self, user_message: str, agent_response: str, sentiment: float = 0):
        """
        Recuerda una interacción
        sentiment: -1 (negativo) a 1 (positivo)
        """
        self.short_term.append({
            "user": user_message[:200],
            "agent": agent_response[:200],
            "sentiment": sentiment,
            "timestamp": datetime.now().isoformat()
        })
        
        if len(self.short_term) > 10:
            self.short_term.pop(0)
        
        # Actualizar relación basada en sentimiento
        self.relationship_status += sentiment * 0.1
        self.relationship_status = max(-10, min(10, self.relationship_status))
    
    def get_context(self, current_topic: str = "") -> str:
        """Obtiene contexto para personalizar respuesta"""
        context = ""
        
        if self.relationship_status > 3:
            context += " (usuario con buena relación) "
        elif self.relationship_status < -3:
            context += " (relación tensa, ser cuidadoso) "
        
        return context