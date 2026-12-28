# ============================
# CLASE 2: AdvancedNLPProcessor (VERSIÓN MEJORADA COMPLETA)
# ============================
import re
import json
import random
from collections import Counter
from typing import Dict, List

class AdvancedNLPProcessor:
    def __init__(self, nlp_json_path=None):
        self.nlp_config = {}
        self._cached_normalizations = {}
        self._cached_intentions = {}  # Nuevo: cache de intenciones
        self._init_basic_nlp()
        if nlp_json_path:
            self._load_nlp_config(nlp_json_path)
        
        # Patrones mejorados para detección avanzada
        self._init_enhanced_patterns()

    def _init_basic_nlp(self):
        """Inicializa NLP básico sin JSON - CORREGIDO"""
        self.abreviaturas = {
            'q': 'que', 'k': 'que', 'd': 'de', 'x': 'por', 'm': 'me',
            't': 'te', 's': 'se', 'xq': 'porque', 'pq': 'porque',
            'tb': 'tambien', 'tmb': 'tambien', 'bn': 'bien',
            'xfa': 'por favor', 'grax': 'gracias', 'dps': 'despues',
            'cm': 'como', 'dnd': 'donde', 'cnd': 'cuando',
            'wsp': 'qué tal', 'hl': 'hola', 'bns': 'buenas',
            'tqm': 'te quiero mucho', 'tk': 'te quiero',
            'pls': 'por favor', 'ok': 'ok', 'vale': 'vale',
            'gg': 'buen juego', 'lol': 'jaja', 'xd': 'risa',
            'omg': 'oh por dios', 'wtf': 'qué demonios',
            'fb': 'facebook', 'ig': 'instagram', 'yt': 'youtube',
            'pc': 'computadora', 'cel': 'celular', 'wifi': 'wifi',
            'game': 'juego', 'gamer': 'gamer', 'lvl': 'nivel'
        }

        self.correcciones_foneticas = {
            'aser': 'hacer', 'abia': 'había', 'alla': 'haya',
            'ay': 'hay', 'echo': 'hecho', 'olla': 'hola',
            'asta': 'hasta', 'ablr': 'hablar', 'enpesar': 'empezar',
            'ansina': 'así', 'agora': 'ahora', 'haiga': 'haya',
            'istes': 'hiciste', 'tubo': 'tuvo',
            'bino': 'vino', 'bimos': 'vimos', 'bay': 'vay',
            'cavallo': 'caballo', 'dotor': 'doctor', 'ejército': 'ejército',
            'güeno': 'bueno', 'muncho': 'mucho', 'naiden': 'nadie',
            'pior': 'peor', 'vide': 'vi', 'yegar': 'llegar'
        }

        self.patrones_intencion = {
            'saludo': re.compile(r'^(hola|ola|buenas|hey|hi|hello|saludos|holi|holis|wena|wenas|hl|hla|buen|hlo)', re.I),
            'despedida': re.compile(r'(adios|chao|bye|hasta|nos vemos|me voy|bye|bai|xau|hlg|nvs)$', re.I),
            'pregunta': re.compile(r'.*\?$|^(que|como|cuando|donde|porque|quien|cual|porq|xq|pq|dnd|cnd|cm)', re.I),
            'gratitud': re.compile(r'(gracias|grax|thx|thanks|gcias|grcias|grcia|ty|thank|grasias)', re.I),
            'anime': re.compile(r'(anime|manga|isekai|overlord|rimuru|slime|naruto|onepiece|bleach|aot|waifu|senpai|opening|ending)', re.I),
            'cafe': re.compile(r'(cafe|coffe|cofee|café|latte|espresso|capuchino|barista|taza|cafetera)', re.I),
            'tecnologia': re.compile(r'(pc|compu|laptop|celular|wifi|internet|online|game|gamer|juego|nivel|xp|facebook|instagram|youtube)', re.I),
            'matematicas': re.compile(r'(calcula|suma|resta|multiplica|divide|operacion|matematicas|ecuacion|numero|calculo)', re.I)
        }

    def _init_enhanced_patterns(self):
        """Inicializa patrones mejorados para detección avanzada"""
        self.patrones_mejorados = {
            'agregar_tarea': [
                r'(?:añadir|agregar|crear|nueva).{0,5}(?:tarea|recordatorio|pendiente|recordar)',
                r'(?:necesito|quiero|debo|tengo.{0,3}que).{0,10}(?:recordar|hacer|completar|realizar)',
                r'pon.{0,5}en.{0,5}lista',
                r'me.{0,5}recuerdas.{0,5}que',
                r'no.{0,5}quiero.{0,5}olvidar'
            ],
            'consultar_tareas': [
                r'(?:que|qué).{0,5}tengo.{0,5}hacer',
                r'(?:mostrar|listar|ver).{0,5}tareas',
                r'tareas.{0,5}pendientes',
                r'que.{0,5}pendiente',
                r'mis.{0,5}tareas',
                r'que.{0,5}debo.{0,5}hoy'
            ],
            'completar_tarea': [
                r'(?:completar|terminar|finalizar|hecho|listo).{0,5}tarea',
                r'tarea.{0,5}(?:completada|terminada|lista|hecha)',
                r'ya.{0,5}hice.{0,5}tarea',
                r'marcar.{0,5}tarea.{0,5}como.{0,5}completada',
                r'listo.{0,5}con.{0,5}la.{0,5}tarea'
            ],
            'recordatorio_especifico': [
                r'recordarme.{0,10}las.{0,3}\d{1,2}',
                r'mañana.{0,10}a.{0,3}\d{1,2}',
                r'el.{0,5}\d{1,2}.{0,5}de.{0,5}\w+',
                r'para.{0,5}el.{0,5}\d{1,2}',
                r'a.{0,5}las.{0,5}\d{1,2}'
            ],
            'saludo_personalizado': [
                r'hola.{0,5}ania',
                r'buenos.{0,5}dias.{0,5}ania',
                r'buenas.{0,5}tardes.{0,5}ania',
                r'oye.{0,5}ania',
                r'ania.{0,5}hola'
            ],
            'estado_animo': [
                r'como.{0,5}te.{0,5}sientes',
                r'estas.{0,5}bien',
                r'que.{0,5}tal.{0,5}tu.{0,5}día',
                r'como.{0,5}andas',
                r'todo.{0,5}bien.{0,5}contigo'
            ],
            'eliminar_tarea': [
                r'(?:eliminar|borrar|quitar|remover).{0,5}tarea',
                r'ya.{0,5}no.{0,5}necesito.{0,5}la.{0,5}tarea',
                r'borra.{0,5}la.{0,5}tarea',
                r'elimina.{0,5}el.{0,5}recordatorio'
            ],
            'buscar_tarea': [
                r'buscar.{0,5}tarea',
                r'donde.{0,5}esta.{0,5}la.{0,5}tarea',
                r'encontrar.{0,5}tarea',
                r'tarea.{0,5}numero',
                r'cual.{0,5}es.{0,5}la.{0,5}tarea'
            ],
            'resumen_diario': [
                r'resumen.{0,5}del.{0,5}día',
                r'que.{0,5}tengo.{0,5}hoy',
                r'tareas.{0,5}de.{0,5}hoy',
                r'plan.{0,5}para.{0,5}hoy',
                r'agenda.{0,5}de.{0,5}hoy'
            ]
        }

    def procesar_texto_rapido(self, texto):
        if not texto or not texto.strip():
            return texto
        cache_key = texto.lower().strip()
        if cache_key in self._cached_normalizations:
            return self._cached_normalizations[cache_key]
        original = texto
        texto = texto.strip().lower()
        texto = self._normalizar_emojis(texto)
        texto = re.sub(r'(.)\1{3,}', r'\1\1', texto)
        texto = re.sub(r'[!?]{3,}', '!', texto)
        palabras = texto.split()
        for i, palabra in enumerate(palabras):
            if palabra in self.abreviaturas:
                palabras[i] = self.abreviaturas[palabra]
            elif palabra in self.correcciones_foneticas:
                palabras[i] = self.correcciones_foneticas[palabra]
            elif 'xfa' in palabra:
                palabras[i] = palabra.replace('xfa', 'por favor')
            elif 'dps' in palabra:
                palabras[i] = palabra.replace('dps', 'después')
            elif 'tmb' in palabra:
                palabras[i] = palabra.replace('tmb', 'también')
        texto = ' '.join(palabras)
        texto = self._reemplazar_jerga_por_categoria(texto)
        texto = self._corregir_ortografia_rapida(texto)
        texto = ' '.join(texto.split())
        self._cached_normalizations[cache_key] = texto
        if len(self._cached_normalizations) > 1000:
            keys = list(self._cached_normalizations.keys())[-500:]
            self._cached_normalizations = {k: self._cached_normalizations[k] for k in keys}
        return texto

    def _normalizar_emojis(self, texto):
        emoji_patterns = [
            (r'[😀-🙏]{3,}', lambda m: m.group()[0]),
            (r'[❤️🔥⭐🌟✨🎉🎊🎈]{3,}', lambda m: m.group()[0]),
            (r'😂{2,}', '😂'),
            (r'🥺{2,}', '🥺'),
            (r'😍{2,}', '😍'),
        ]
        for pattern, replacement in emoji_patterns:
            texto = re.sub(pattern, replacement, texto)
        return texto

    def _reemplazar_jerga_por_categoria(self, texto):
        if self.nlp_config.get('jerga'):
            palabras = texto.split()
            for i, palabra in enumerate(palabras):
                if palabra in self.nlp_config['jerga']:
                    palabras[i] = self.nlp_config['jerga'][palabra]
            texto = ' '.join(palabras)
        categorias_deteccion = {
            'internet': ['gg', 'lol', 'xd', 'omg', 'wtf', 'brb', 'afk', 'imo', 'tbh', 'nvm', 'idk', 'smh'],
            'tecnologia': ['pc', 'laptop', 'cel', 'wifi', 'online', 'app', 'web', 'link'],
            'anime': ['anm', 'mng', 'ovl', 'rmr', 'slm', 'sk', 'waifu', 'senpai', 'tsundere'],
            'juegos': ['game', 'gamer', 'lvl', 'xp', 'win', 'lose', 'play', 'pvp', 'pve'],
            'comida': ['cfe', 'pz', 'pn', 'pzza', 'burguer', 'taco', 'helado'],
            'emociones': ['tqm', 'tk', 'xoxo', 'jaja', 'jeje', 'xd', 'sad', 'cry', 'angry'],
        }
        palabras = texto.split()
        for i, palabra in enumerate(palabras):
            for categoria, terminos in categorias_deteccion.items():
                if palabra in terminos:
                    palabras[i] = f"[{categoria}]{palabra}"
                    break
        return ' '.join(palabras)

    def _corregir_ortografia_rapida(self, texto):
        """Correcciones rápidas de ortografía común"""
        correcciones = {
            'a ver': 'haber',
            'haber si': 'a ver si',
            'halla': 'haya',
            'echo': 'hecho',
            'iba': 'había',
            'tengo que': 'tengo que',
            'puedo que': 'puede que',
            'de que': 'de que',
            'el que': 'el que',
            'la cual': 'la cual',
            'por lo cual': 'por lo cual',
            'sin embargo': 'sin embargo',
            'no obstante': 'no obstante',
            'por tanto': 'por tanto',
            'es decir': 'es decir',
        }

        for incorrecto, correcto in correcciones.items():
            texto = texto.replace(incorrecto, correcto)
        return texto

    def detectar_intencion_rapida(self, texto):
        texto_procesado = self.procesar_texto_rapido(texto)
        for intencion, patron in self.patrones_intencion.items():
            if patron.search(texto_procesado):
                return intencion
        categoria = self._detectar_categoria_especifica(texto_procesado)
        if categoria:
            return categoria
        estructura = self._analizar_estructura_frase(texto_procesado)
        if estructura:
            return estructura
        return 'conversacion'

    def detectar_intencion_avanzada(self, texto: str, contexto: List[str] = None) -> Dict:
        """Detección avanzada de intención con contexto - NUEVO MÉTODO"""
        texto_procesado = self.procesar_texto_rapido(texto)
        
        # Verificar caché primero
        cache_key = f"{texto_procesado[:50]}_{hash(str(contexto) if contexto else '')}"
        if cache_key in self._cached_intentions:
            return self._cached_intentions[cache_key].copy()
        
        # Análisis de estructura mejorado
        analisis = {
            'intencion_principal': 'conversacion',
            'intenciones_secundarias': [],
            'certeza': 0.5,
            'accion_requerida': None,
            'parametros': {},
            'texto_original': texto,
            'texto_procesado': texto_procesado
        }
        
        # 1. Detección por patrones mejorados
        intent_matches = {}
        
        for intencion, patrones in self.patrones_mejorados.items():
            for patron in patrones:
                if re.search(patron, texto_procesado, re.IGNORECASE):
                    if intencion not in intent_matches:
                        intent_matches[intencion] = 0
                    intent_matches[intencion] += 1
        
        # Determinar intención principal
        if intent_matches:
            # Ordenar por número de coincidencias
            sorted_intents = sorted(intent_matches.items(), key=lambda x: x[1], reverse=True)
            analisis['intencion_principal'] = sorted_intents[0][0]
            analisis['certeza'] = min(0.5 + (sorted_intents[0][1] * 0.1), 1.0)
            
            # Añadir intenciones secundarias
            if len(sorted_intents) > 1:
                for intent_name, count in sorted_intents[1:3]:  # Máximo 2 secundarias
                    if count > 0:
                        analisis['intenciones_secundarias'].append(intent_name)
        
        # 2. Extraer parámetros específicos
        analisis['parametros'] = self._extraer_parametros(texto_procesado)
        
        # 3. Usar contexto si está disponible
        if contexto and len(contexto) > 0:
            contexto_str = " ".join(contexto[-3:]).lower()
            
            # Si el contexto habla de tareas, reforzar
            if any(palabra in contexto_str for palabra in ['tarea', 'pendiente', 'hacer', 'recordar']):
                if analisis['intencion_principal'] in ['agregar_tarea', 'consultar_tareas', 'completar_tarea']:
                    analisis['certeza'] = min(analisis['certeza'] + 0.15, 1.0)
            
            # Si el contexto es saludo, mantener
            if any(palabra in contexto_str for palabra in ['hola', 'buenos', 'buenas']):
                if analisis['intencion_principal'] == 'saludo_personalizado':
                    analisis['certeza'] = min(analisis['certeza'] + 0.1, 1.0)
        
        # 4. Determinar acción requerida
        acciones = {
            'agregar_tarea': 'añadir_tarea',
            'consultar_tareas': 'listar_tareas',
            'completar_tarea': 'completar_tarea',
            'eliminar_tarea': 'eliminar_tarea',
            'buscar_tarea': 'buscar_tarea',
            'recordatorio_especifico': 'crear_recordatorio',
            'resumen_diario': 'resumen_diario',
            'estado_animo': 'responder_estado'
        }
        
        if analisis['intencion_principal'] in acciones:
            analisis['accion_requerida'] = acciones[analisis['intencion_principal']]
        
        # 5. Verificar si es pregunta
        if texto.strip().endswith('?') and analisis['intencion_principal'] == 'conversacion':
            analisis['intencion_principal'] = 'pregunta'
            analisis['certeza'] = 0.7
        
        # 6. Guardar en caché
        self._cached_intentions[cache_key] = analisis.copy()
        if len(self._cached_intentions) > 200:
            keys = list(self._cached_intentions.keys())[-100:]
            self._cached_intentions = {k: self._cached_intentions[k] for k in keys}
        
        return analisis

    def _extraer_parametros(self, texto: str) -> Dict:
        """Extrae parámetros específicos del texto - NUEVO MÉTODO"""
        params = {
            'tarea_descripcion': None,
            'fecha': None,
            'hora': None,
            'prioridad': None,
            'categoria': None,
            'numero_tarea': None,
            'palabras_clave': []
        }
        
        # Extraer palabras clave
        palabras = texto.split()
        palabras_clave = []
        for palabra in palabras:
            if len(palabra) > 3 and palabra not in ['hola', 'como', 'estas', 'puedes', 'quiero']:
                palabras_clave.append(palabra)
        params['palabras_clave'] = palabras_clave[:5]  # Máximo 5 palabras clave
        
        # Extraer descripción de tarea (más inteligente)
        desc_patterns = [
            r'(?:de|sobre|para|acerca)\s+(.+)',
            r'tarea\s+(?:de|sobre|para)?\s*(.+)',
            r'que\s+(?:debo|necesito|tengo.que)\s+(.+)',
            r'recordar\s+(?:que|de|para)\s+(.+)',
            r'(?:hacer|realizar|completar)\s+(.+)'
        ]
        
        descripcion_encontrada = None
        for pattern in desc_patterns:
            match = re.search(pattern, texto, re.IGNORECASE)
            if match:
                desc = match.group(1).strip()
                # Limpiar descripción de indicadores temporales
                desc_limpia = re.sub(r'\b(?:para|el|la|las|los|de|mañana|hoy|pasado)\s+\d+', '', desc)
                desc_limpia = re.sub(r'\b(?:a\s+las|al\s+mediodía|por\s+la)\s+\S+', '', desc_limpia)
                desc_limpia = desc_limpia.strip()
                
                if len(desc_limpia) > 3 and desc_limpia not in ['que', 'como', 'donde']:
                    descripcion_encontrada = desc_limpia
                    break
        
        params['tarea_descripcion'] = descripcion_encontrada
        
        # Extraer fecha (patrones más completos)
        fecha_patterns = [
            r'(\d{1,2}/\d{1,2}(?:/\d{2,4})?)',           # 15/12 o 15/12/2024
            r'(\d{1,2}-\d{1,2}(?:-\d{2,4})?)',           # 15-12 o 15-12-2024
            r'el\s+(\d{1,2})\s+de\s+(\w+)',              # el 15 de diciembre
            r'para\s+el\s+(\d{1,2})',                    # para el 15
            r'día\s+(\d{1,2})',                          # día 15
            r'(\d{1,2})\s+del\s+(\w+)'                   # 15 del diciembre
        ]
        
        for pattern in fecha_patterns:
            match = re.search(pattern, texto, re.IGNORECASE)
            if match:
                if len(match.groups()) > 1:
                    params['fecha'] = f"{match.group(1)} de {match.group(2)}"
                else:
                    params['fecha'] = match.group()
                break
        
        # Detectar "hoy" o "mañana"
        if 'hoy' in texto.lower():
            params['fecha'] = 'hoy'
        elif 'mañana' in texto.lower() and 'pasado' not in texto.lower():
            params['fecha'] = 'mañana'
        elif 'pasado mañana' in texto.lower():
            params['fecha'] = 'pasado mañana'
        
        # Extraer hora
        hora_patterns = [
            r'a\s+las\s+(\d{1,2})(?::(\d{2}))?\s*(?:horas|hs|h)?',  # a las 10 o a las 10:30
            r'(\d{1,2})(?::(\d{2}))?\s*(?:horas|hs|h)',              # 10 horas o 10:30h
            r'para\s+las\s+(\d{1,2})',                               # para las 10
            r'al\s+mediodía',                                        # al mediodía
            r'por\s+la\s+(?:mañana|tarde|noche)'                     # por la mañana
        ]
        
        for pattern in hora_patterns:
            match = re.search(pattern, texto.lower())
            if match:
                if 'mediodía' in pattern:
                    params['hora'] = '12:00'
                elif 'mañana' in pattern:
                    params['hora'] = 'mañana'
                elif 'tarde' in pattern:
                    params['hora'] = 'tarde'
                elif 'noche' in pattern:
                    params['hora'] = 'noche'
                else:
                    hora = match.group(1)
                    minutos = match.group(2) if match.group(2) else "00"
                    params['hora'] = f"{hora.zfill(2)}:{minutos}"
                break
        
        # Extraer prioridad
        prioridad_keywords = {
            'alta': ['urgente', 'importante', 'crítico', 'prioridad alta', 'inmediato'],
            'media': ['normal', 'regular', 'importante', 'cuando puedas'],
            'baja': ['baja', 'tranquilo', 'sin prisa', 'cuando tengas tiempo']
        }
        
        for nivel, keywords in prioridad_keywords.items():
            if any(keyword in texto.lower() for keyword in keywords):
                params['prioridad'] = nivel
                break
        
        # Extraer número de tarea
        num_matches = re.findall(r'tarea\s+(\d+)|#(\d+)', texto)
        if num_matches:
            for match in num_matches:
                for num in match:
                    if num:
                        params['numero_tarea'] = int(num)
                        break
                if params['numero_tarea']:
                    break
        
        # Extraer categoría
        categorias = {
            'personal': ['personal', 'personalmente', 'mi', 'mis'],
            'trabajo': ['trabajo', 'oficina', 'laboral', 'empleo', 'jefe'],
            'estudio': ['estudio', 'universidad', 'colegio', 'examen', 'tarea escolar'],
            'salud': ['salud', 'médico', 'doctor', 'hospital', 'ejercicio', 'dieta'],
            'casa': ['casa', 'hogar', 'limpieza', 'compras', 'supermercado']
        }
        
        for cat, keywords in categorias.items():
            if any(keyword in texto.lower() for keyword in keywords):
                params['categoria'] = cat
                break
        
        return params

    def _detectar_categoria_especifica(self, texto):
        palabras = texto.lower().split()
        categorias_keywords = {
            'anime': ['anime', 'manga', 'isekai', 'overlord', 'rimuru', 'naruto', 'one piece', 'bleach', 'attack titan', 'waifu', 'senpai', 'opening', 'ending'],
            'cafe': ['café', 'coffee', 'espresso', 'latte', 'capuchino', 'barista', 'taza', 'cafetera'],
            'tecnologia': ['computadora', 'pc', 'laptop', 'celular', 'teléfono', 'wifi', 'internet', 'red', 'app', 'aplicación'],
            'matematicas': ['calcular', 'sumar', 'restar', 'multiplicar', 'dividir', 'ecuación', 'número', 'valor', 'operación'],
        }
        for categoria, keywords in categorias_keywords.items():
            matches = sum(1 for palabra in palabras if palabra in keywords)
            if matches >= 1:
                densidad = matches / max(len(palabras), 1)
                if densidad >= 0.3:
                    return categoria
        return None

    def _analizar_estructura_frase(self, texto):
        texto = texto.lower().strip()
        if texto.endswith('?') or texto.startswith(('quién', 'qué', 'cuándo', 'dónde', 'cómo', 'por qué', 'cuál')):
            return 'pregunta_especifica'
        if texto.endswith('!') or any(word in texto for word in ['increíble', 'asombroso', 'genial', 'fantástico']):
            return 'exclamacion'
        if len(texto.split()) <= 5 and not texto.endswith('?'):
            if any(word in texto for word in ['sí', 'no', 'claro', 'exacto', 'correcto']):
                return 'afirmacion'
        if any(word in texto for word in ['no', 'nunca', 'jamás', 'tampoco', 'ninguno']):
            return 'negacion'
        if any(word in texto for word in ['más que', 'menos que', 'mejor que', 'peor que', 'igual que']):
            return 'comparacion'
        return None

    def enriquecer_respuesta_con_jerga(self, respuesta_base, categoria_detectada=None):
        if not categoria_detectada:
            categoria_detectada = self._detectar_categoria_en_respuesta(respuesta_base)
        enriquecimientos = {
            'anime': [" ¡Waku waku!", " ¡Nivel protagonista de isekai!", " *hace el gesto de peace*"],
            'cafe': [" *toma un sorbo de café*", " Perfecto para acompañar con un flat white."],
            'tecnologia': [" *procesando...*", " ¡Render completado!"],
            'matematicas': [" ¡Cálculo preciso como π!", " *modo matemático activado*"],
            'tareas': [" 📝", " ¡Productividad activada!", " *revisa lista*"],
            'recordatorio': [" ⏰", " ¡Recordatorio configurado!", " *alarma mental activada*"]
        }
        if categoria_detectada in enriquecimientos and random.random() > 0.5:
            enriquecimiento = random.choice(enriquecimientos[categoria_detectada])
            respuesta_base = f"{respuesta_base} {enriquecimiento}"
        respuesta_base = self._añadir_emoji_contextual(respuesta_base)
        return respuesta_base

    def _detectar_categoria_en_respuesta(self, respuesta):
        respuesta_lower = respuesta.lower()
        categorias_palabras = {
            'anime': ['anime', 'manga', 'isekai', 'rimuru', 'overlord'],
            'cafe': ['café', 'coffee', 'espresso', 'taza', 'barista'],
            'tecnologia': ['código', 'programa', 'app', 'software', 'hardware'],
            'matematicas': ['calcular', 'número', 'operación', 'suma', 'resta'],
            'tareas': ['tarea', 'pendiente', 'completar', 'lista', 'recordatorio'],
            'recordatorio': ['recordar', 'alarma', 'hora', 'fecha', 'aviso']
        }
        for categoria, palabras in categorias_palabras.items():
            if any(palabra in respuesta_lower for palabra in palabras):
                return categoria
        return 'general'

    def _añadir_emoji_contextual(self, texto):
        texto_lower = texto.lower()
        contexto_emojis = {
            'feliz': ['😊', '😄', '🌟'],
            'triste': ['😔', '🥺', '💔'],
            'sorprendido': ['😲', '🤯', '🎉'],
            'tecnologico': ['💻', '📱', '⚡'],
            'anime': ['🎌', '🌸', '🎵'],
            'cafe': ['☕', '🍮', '🥐'],
            'matematicas': ['π', '∑', '√'],
            'tareas': ['📝', '✅', '📋'],
            'recordatorio': ['⏰', '🔔', '📅']
        }
        contextos_detectados = []
        if any(word in texto_lower for word in ['feliz', 'contento', 'alegre', 'genial']):
            contextos_detectados.append('feliz')
        if any(word in texto_lower for word in ['triste', 'mal', 'problema', 'difícil']):
            contextos_detectados.append('triste')
        if any(word in texto_lower for word in ['tarea', 'pendiente', 'lista']):
            contextos_detectados.append('tareas')
        if any(word in texto_lower for word in ['recordar', 'alarma', 'hora']):
            contextos_detectados.append('recordatorio')
        
        if contextos_detectados and random.random() < 0.4:
            contexto = random.choice(contextos_detectados)
            if contexto in contexto_emojis:
                emoji = random.choice(contexto_emojis[contexto])
                return f"{emoji} {texto}" if random.random() > 0.5 else f"{texto} {emoji}"
        return texto

    def _load_nlp_config(self, json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.nlp_config = {'variaciones': {}, 'jerga': {}, 'patrones_flexibles': {}}
            if "variaciones_y_sinonimos" in data:
                for cat in data["variaciones_y_sinonimos"].get("categorias", []):
                    intencion = cat.get("intencion")
                    if intencion:
                        self.nlp_config['variaciones'][intencion] = cat.get("variaciones", [])
            if "jerga_y_coloquialismos" in data:
                for cat in data["jerga_y_coloquialismos"].get("categorias", []):
                    for term in cat.get("terminos", []):
                        if "jerga" in term:
                            self.nlp_config['jerga'][term["jerga"]] = term.get("significado", term["jerga"])
        except Exception as e:
            print(f"❌ Error cargando NLP: {e}")

    # Método auxiliar para obtener análisis rápido
    def analizar_rapido(self, texto):
        """Análisis rápido de texto con todos los métodos"""
        return {
            'texto_original': texto,
            'texto_procesado': self.procesar_texto_rapido(texto),
            'intencion_rapida': self.detectar_intencion_rapida(texto),
            'categoria': self._detectar_categoria_especifica(texto),
            'parametros': self._extraer_parametros(texto)
        }