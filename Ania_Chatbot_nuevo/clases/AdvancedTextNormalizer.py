# ============================
# CLASE 3: AdvancedTextNormalizer (CORREGIDA Y LISTA PARA USAR)
# ============================
import re

class AdvancedTextNormalizer:
    """Normalizador de texto avanzado para múltiples variantes"""
    
    def __init__(self):
        self.slang_dict = self._create_slang_dictionary()
        self.accent_mapping = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
            'ñ': 'n', 'Ñ': 'N', 'ü': 'u', 'Ü': 'U'
        }

    def _create_slang_dictionary(self):
        """Diccionario plano de jerga/abreviaturas para normalización rápida"""
        # Diccionario organizado por categorías (solo para legibilidad)
        categories = {
            # ==================== SALUDOS Y DESPEDIDAS ====================
            'saludos': {
                'hla': 'hola', 'hl': 'hola', 'hlo': 'hola', 'hli': 'holi',
                'hlis': 'holis', 'hol': 'hola', 'holi': 'holi', 'ola': 'hola',
                'bnas': 'buenas', 'bns': 'buenas', 'bn': 'buenas',
                'wena': 'buena', 'wenas': 'buenas', 'wenos': 'buenos',
                'bno': 'bueno', 'bna': 'buena', 'bnd': 'buen día',
                'bnds': 'buenos días', 'bnt': 'buenas tardes',
                'bnn': 'buenas noches', 'bs': 'buenas',
                'xau': 'chao', 'xao': 'chao', 'by': 'bye', 'bai': 'bye',
                'adio': 'adiós', 'ad': 'adiós', 'hs': 'hasta',
                'hst': 'hasta', 'hlg': 'hasta luego', 'hlugo': 'hasta luego',
                'hpr': 'hasta pronto', 'hma': 'hasta mañana',
                'nvs': 'nos vemos', 'nv': 'nos vemos', 'tq': 'te quedo',
                'slds': 'saludos', 'sld': 'saludo', 'sal': 'saludos',
                'hey': 'hola', 'hei': 'hola', 'ea': 'hola',
                'yop': 'hola', 'wsp': 'qué tal', 'ws': 'qué tal',
            },
            # ==================== PRONOMBRES Y PARTÍCULAS ====================
            'pronombres': {
                'm': 'me', 't': 'te', 's': 'se', 'ns': 'nos',
                'n': 'no', 'si': 'sí', 'q': 'que', 'k': 'que',
                'ke': 'qué', 'd': 'de', 'x': 'por',
                'cn': 'con', 'sn': 'sin', 'en': 'en', 'a': 'a',
                'e': 'el', 'l': 'el', 'la': 'la', 'lo': 'lo',
                'un': 'un', 'una': 'una', 'yo': 'yo', 'tu': 'tú',
                'el': 'él', 'ella': 'ella', 'nos': 'nosotros',
                'vos': 'vosotros', 'ellos': 'ellos',
            },
            # ==================== PREGUNTAS Y DUDAS ====================
            'preguntas': {
                'cm': 'cómo', 'cmo': 'cómo', 'komo': 'cómo',
                'kmo': 'cómo', 'km': 'cómo', 'q': 'qué',
                'ke': 'qué', 'k': 'qué', 'dnd': 'dónde',
                'onde': 'dónde', 'dnde': 'dónde',
                'cnd': 'cuándo', 'knd': 'cuándo', 'cundo': 'cuándo',
                'xq': 'por qué', 'xk': 'por qué', 'pq': 'por qué',
                'porq': 'por qué', 'qien': 'quién', 'kien': 'quién',
                'kn': 'quién', 'cual': 'cuál', 'kal': 'cuál',
                'cualk': 'cualquier', 'cuant': 'cuánto', 'knt': 'cuánto',
                'cnt': 'cuánto', 'pa': 'para', 'paq': 'para qué',
                'com': 'cómo', 'kom': 'cómo',
            },
            # ==================== ADVERBIOS Y CONECTORES ====================
            'adverbios': {
                'tb': 'también', 'tmb': 'también', 'tambn': 'también',
                'tmbn': 'también', 'tamp': 'tampoco', 'tmp': 'tampoco',
                'tampc': 'tampoco', 'solo': 'sólo', 'sol': 'solo',
                'sn': 'sin', 'cn': 'con', 'mas': 'más', 'ms': 'más',
                'men': 'menos', 'mns': 'menos', 'muy': 'muy', 'my': 'muy',
                'mcho': 'mucho', 'mch': 'mucho', 'muxo': 'mucho',
                'poco': 'poco', 'pco': 'poco', 'pronto': 'pronto',
                'prnt': 'pronto', 'desp': 'después', 'dsp': 'después',
                'dps': 'después', 'antes': 'antes', 'ant': 'antes',
                'luego': 'luego', 'lgo': 'luego', 'aquí': 'aquí',
                'aki': 'aquí', 'aka': 'aquí', 'ahi': 'ahí', 'ai': 'ahí',
                'alla': 'allá', 'aya': 'allá', 'alli': 'allí',
            },
            # ==================== EMOCIONES Y EXPRESIONES ====================
            'emociones': {
                'tqm': 'te quiero mucho', 'tki': 'te quiero',
                'tk': 'te quiero', 't amo': 'te amo', 'tam': 'te amo',
                'amo': 'amo', 'quiero': 'quiero', 'qro': 'quiero',
                'xoxo': 'besos y abrazos', 'xxx': 'besos',
                'bbb': 'besos', 'abz': 'abrazos', 'bes': 'beso',
                'bso': 'beso', 'bs': 'beso',
                'jaja': 'jaja', 'jajaja': 'jajaja', 'jeje': 'jeje',
                'lol': 'jajaja', 'haha': 'jaja', 'hehe': 'jeje', 'xd': 'risa',
                'sad': 'triste', 'trist': 'triste', 'f': 'f',
                'cry': 'llorar', ':(': 'triste',
                'wow': 'wow', 'omg': 'oh por dios', 'wtf': 'qué demonios',
                'angry': 'enojado', 'grr': 'grrr', '>:/': 'molesto',
            },
            # ==================== ANIME Y CULTURA POP ====================
            'anime_cultura': {
                'anm': 'anime', 'mng': 'manga', 'ovl': 'overlord',
                'rmr': 'rimuru', 'slm': 'slime', 'sk': 'isekai',
                'waifu': 'waifu', 'kawaii': 'kawaii', 'senpai': 'senpai',
                'tsundere': 'tsundere', 'yandere': 'yandere',
                'op': 'opening', 'ed': 'ending',
            },
            # ==================== COMIDA Y BEBIDAS ====================
            'comida': {
                'cfe': 'café', 'cafe': 'café', 'coffe': 'café',
                'latte': 'latte', 'espresso': 'espresso', 'capu': 'capuchino',
                'pz': 'pizza', 'pan': 'pan', 'hamb': 'hamburguesa',
                'helado': 'helado', 'pastel': 'pastel',
            },
            # ==================== TECNOLOGÍA Y REDES ====================
            'tecnologia': {
                'pc': 'computadora', 'compu': 'computadora',
                'laptop': 'laptop', 'cel': 'celular', 'celu': 'celular',
                'wifi': 'wifi', 'fb': 'facebook', 'ig': 'instagram',
                'yt': 'youtube', 'wa': 'whatsapp', 'game': 'juego',
                'gamer': 'gamer', 'lvl': 'nivel', 'xp': 'experiencia',
            },
            # ==================== CORTESÍA ====================
            'cortesia': {
                'xfa': 'por favor', 'pls': 'por favor', 'porfa': 'por favor',
                'grax': 'gracias', 'gcias': 'gracias', 'thx': 'gracias',
                'ty': 'gracias', 'denada': 'de nada', 'perdon': 'perdón',
                'sorry': 'lo siento', 'disc': 'disculpa',
            },
            # ==================== MODISMOS ====================
            'modismos': {
                'vale': 'vale', 'ok': 'ok', 'dale': 'dale',
                'wey': 'wey', 'güey': 'güey', 'che': 'che',
                'boludo': 'boludo', 'parce': 'parcero', 'weon': 'weón',
            },
            # ==================== INTERNET Y MEMES ====================
            'internet_memes': {
                'gg': 'buen juego', 'brb': 'vuelvo pronto', 'afk': 'lejos del teclado',
                'imo': 'en mi opinión', 'tbh': 'para ser honesto',
                'idk': 'no sé', 'smh': 'sacudiendo mi cabeza',
            }
        }

        # Convertir a diccionario plano
        flat_dict = {}
        for category in categories.values():
            flat_dict.update(category)
        return flat_dict

    def normalize_text(self, text):
        """Normaliza texto en TODAS sus variantes"""
        if not text:
            return ""
        # Convertir a minúsculas
        text = text.lower()
        # 1. Eliminar caracteres especiales pero mantener significado
        text = re.sub(r'[^\w\sáéíóúñü¡!¿?.,:;]', ' ', text)
        # 2. Normalizar tildes y caracteres especiales
        for accent, normal in self.accent_mapping.items():
            text = text.replace(accent, normal)
        # 3. Reemplazar jerga/abreviaturas
        words = text.split()
        normalized_words = []
        for word in words:
            if word in self.slang_dict:
                normalized_words.append(self.slang_dict[word])
            else:
                normalized_words.append(word)
        text = ' '.join(normalized_words)
        # 4. Normalizar repeticiones de caracteres
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)
        # 5. Normalizar signos de puntuación repetidos
        text = re.sub(r'[!?]{2,}', '!', text)
        text = re.sub(r'[,.]{2,}', ',', text)
        # 6. Eliminar espacios extra
        text = ' '.join(text.split())
        return text.strip()