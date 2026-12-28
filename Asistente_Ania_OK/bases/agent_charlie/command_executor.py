# command_executor.py
import subprocess
import os
import webbrowser
import pyautogui
import psutil
import re
import threading
from pathlib import Path
from datetime import datetime
import ctypes
import fnmatch
from thefuzz import fuzz

class CommandExecutor:
    def __init__(self):
        # Mapeo de comandos (versión normalizada -> función)
        self.commands = {}
        self.last_response = ""
        self.last_response_text = ""
        
        # Registrar todos los comandos
        self._register_commands()
        
        # Carpetas base para búsqueda global
        self.search_folders = self._get_search_folders()
        # Extensiones de música
        self.music_extensions = ('.mp3', '.wav', '.flac', '.m4a', '.ogg', '.wma')
        # Extensiones de video
        self.video_extensions = ('.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.mpeg', '.mpg')

    # ==================== REGISTRO DE COMANDOS ====================
    def _register_commands(self):
        """Registra todos los comandos con sus variantes (normalizadas)."""
        commands_map = {
            # Navegadores / web
            "abrir navegador": self._open_browser,
            "buscar en internet": self._google_search,
            "buscar en google": self._google_search,
            
            # Controles de música (AIMP)
            "poner musica": self._play_music,
            "siguiente cancion": self._next_track,
            "cancion anterior": self._prev_track,
            "pausar musica": self._pause_music,
            "reanudar musica": self._resume_music,
            "subir volumen musica": self._volume_up,
            "bajar volumen musica": self._volume_down,
            "volumen al maximo": self._volume_max,
            "silenciar musica": self._volume_mute,
            
            # Controles de películas (PotPlayer)
            "abrir potplayer": self._open_potplayer,
            "poner pelicula": self._play_movie,
            "pausar pelicula": self._pause_movie,
            "siguiente pelicula": self._next_movie,
            "anterior pelicula": self._prev_movie,
            
            # Programas comunes
            "abrir bloc de notas": self._open_notepad,
            "abrir calculadora": self._open_calc,
            "abrir cmd": self._open_cmd,
            "abrir panel de control": self._open_control_panel,
            "abrir firefox": self._open_firefox,
            "abrir chrome": self._open_chrome,
            "abrir explorador": self._open_file_explorer,
            "abrir este equipo": self._open_file_explorer,
            "abrir total commander": self._open_totalc,
            "abrir aimp": self._open_aimp_only,
            
            # Carpetas especiales
            "abrir carpeta de musica": self._open_music_folder,
            "abrir carpeta de descargas": self._open_downloads_folder,
            "abrir carpeta de documentos": self._open_documents_folder,
            "abrir carpeta de videos": self._open_videos_folder,
            
            # Búsqueda global
            "buscar musica": self._search_music,
            "buscar pelicula": self._search_video,
            "buscar archivo": self._search_file,
            "buscar todo": self._search_file,
            
            # Sistema
            "bloquear pc": self._lock_pc,
            "apagar pc": self._shutdown_pc,
            "escribir": self._type_text,
            "decir hora": self._tell_time,
        }
        
        # Añadir variantes generadas automáticamente para comandos populares
        for cmd, func in commands_map.items():
            self.add_command(cmd, func)
            self._add_variants(cmd, func)
    
    def _add_variants(self, base_cmd, func):
        """Genera variantes coloquiales, cubanas, spanglish e inglesas."""
        variants = []
        # Reglas de transformación
        if base_cmd == "poner musica":
            variants = [
                "ponme musica", "pon la musica", "echa musica", "pon musica", "play music",
                "poner cancion", "pon cancion", "prende la musica", "pon la cancion",
                "music on", "reproduce musica", "ponme la musica", "echame musica"
            ]
        elif base_cmd == "siguiente cancion":
            variants = ["siguiente tema", "proxima cancion", "next track", "siguiente canción", "siguiente"]
        elif base_cmd == "cancion anterior":
            variants = ["anterior cancion", "previous track", "atras", "canción anterior"]
        elif base_cmd == "pausar musica":
            variants = ["pausa musica", "para la musica", "pause music", "pausa la musica", "para la canción"]
        elif base_cmd == "reanudar musica":
            variants = ["reproducir musica", "play music", "continua musica", "resume music", "seguir musica"]
        elif base_cmd == "subir volumen musica":
            variants = ["sube la musica", "mas volumen", "aumenta volumen", "volume up", "subir el volumen"]
        elif base_cmd == "bajar volumen musica":
            variants = ["baja la musica", "menos volumen", "reduce volumen", "volume down", "bajar el volumen"]
        elif base_cmd == "abrir bloc de notas":
            variants = ["abre bloc", "notepad", "bloc de notas", "abre el bloc"]
        elif base_cmd == "abrir calculadora":
            variants = ["abre calculadora", "calc", "calculadora", "abre la calc"]
        elif base_cmd == "abrir cmd":
            variants = ["terminal", "consola", "simbolo del sistema", "cmd", "abre el cmd"]
        elif base_cmd == "abrir firefox":
            variants = ["firefox", "navegador firefox", "abre firefox", "abre el firefox"]
        # Añadir para "buscar musica", "buscar pelicula", etc.
        elif base_cmd == "buscar musica":
            variants = ["busca musica", "encuentrame musica", "localiza cancion", "buscar cancion", "search music"]
        elif base_cmd == "buscar pelicula":
            variants = ["buscar peli", "encuentrame pelicula", "localiza pelicula", "buscar video", "search movie"]
        
        for v in variants:
            # Normalizar la variante también
            norm_v = self._normalize_text(v)
            if norm_v not in self.commands:
                self.commands[norm_v] = func
    
    def add_command(self, text, func):
        """Añade un comando después de normalizarlo."""
        norm_text = self._normalize_text(text)
        self.commands[norm_text] = func
    
    # ==================== NORMALIZACIÓN Y MATCHING ====================
    def _normalize_text(self, text):
        """Limpia y normaliza texto para comparación (sin acentos, minúsculas, reemplaza jergas)."""
        # Minúsculas
        text = text.lower().strip()
        # Reemplazar caracteres acentuados
        replacements = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'ü': 'u', 'ñ': 'n', 'ç': 'c'
        }
        for acc, rep in replacements.items():
            text = text.replace(acc, rep)
        # Eliminar signos de puntuación básicos
        text = re.sub(r'[¿¡!?;:,.()\[\]{}"\']', '', text)
        # Reemplazar jergas cubanas y spanglish comunes
        jergas = {
            'abreme': 'abrir', 'abreme': 'abrir', 'abreme el': 'abrir',
            'abreme la': 'abrir', 'echame': 'poner', 'prende': 'poner',
            'ponme': 'poner', 'pon la': 'poner', 'pone': 'poner',
            'reproduce': 'reproducir', 'busca': 'buscar', 'encuentrame': 'buscar',
            'localiza': 'buscar', 'para la': 'pausar', 'sigue': 'reanudar',
            'siguiente canción': 'siguiente cancion', 'anterior canción': 'cancion anterior',
            'sube la': 'subir volumen', 'baja la': 'bajar volumen',
            'mas volumen': 'subir volumen', 'menos volumen': 'bajar volumen',
            'volumen al maximo': 'subir volumen', 'silencia': 'silenciar'
        }
        for jerga, reemplazo in jergas.items():
            text = text.replace(jerga, reemplazo)
        return text
    
    def execute(self, command_text):
        """Encuentra y ejecuta el comando más parecido (fuzzy matching)."""
        norm_cmd = self._normalize_text(command_text)
        best_match = None
        best_score = 0
        
        for cmd in self.commands:
            # Primero probar coincidencia exacta normalizada
            if norm_cmd == cmd:
                best_match = cmd
                best_score = 100
                break
            # Si no, fuzzy matching
            score = fuzz.ratio(norm_cmd, cmd)
            if score > best_score and score > 60:
                best_score = score
                best_match = cmd
        
        if best_match:
            response = self.commands[best_match](command_text)
            self.last_response = response
            self.last_response_text = self._clean_for_speech(response)
            return response
        
        fallback = f"No entendí '{command_text}'. ¿Puedes repetirlo?"
        self.last_response = fallback
        self.last_response_text = "No entendí el comando. Por favor repite."
        return fallback
    
    def _clean_for_speech(self, text):
        """Limpia texto para hacerlo más natural al hablar (elimina emojis y símbolos)."""
        text = re.sub(r'[😊😂🥹😍🤔😴🎉✨☕🎌🧟💝⚡🌟✅❌⚠️🔊🔇🤖👤📊🎯📖⚙️💾🗑️📤🔄]', '', text)
        text = text.replace('*', '').replace(':', ',')
        return text.strip()
    
    def get_last_response_for_speech(self):
        return self.last_response_text if hasattr(self, 'last_response_text') else ""
    
    # ==================== UTILIDADES GENERALES ====================
    def _find_program(self, name):
        """Busca un programa en PATH y en carpetas comunes de Windows."""
        # Primero en PATH
        if os.name == 'nt':
            extensions = os.environ.get('PATHEXT', '').split(os.pathsep)
            for base in os.environ.get('PATH', '').split(os.pathsep):
                for ext in extensions:
                    path = os.path.join(base, name + ext)
                    if os.path.isfile(path):
                        return path
        # Carpetas comunes para programas portables
        common_dirs = [
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            os.environ.get('ProgramFiles', ''),
            os.environ.get('ProgramFiles(x86)', ''),
            os.environ.get('LOCALAPPDATA', ''),
            os.environ.get('APPDATA', '')
        ]
        for base in common_dirs:
            if base:
                for root, dirs, files in os.walk(base):
                    if name.lower() in [f.lower() for f in files]:
                        return os.path.join(root, name)
                    # Buscar sin extensión
                    for f in files:
                        if f.lower().startswith(name.lower()) and os.path.splitext(f)[1].lower() in extensions:
                            return os.path.join(root, f)
        return name  # fallback
    
    def _get_search_folders(self):
        """Devuelve lista de carpetas donde buscar archivos (optimizado)."""
        folders = []
        user_profile = os.path.expanduser("~")
        # Carpetas comunes
        common = [
            os.path.join(user_profile, "Music"),
            os.path.join(user_profile, "Videos"),
            os.path.join(user_profile, "Documents"),
            os.path.join(user_profile, "Desktop"),
            os.path.join(user_profile, "Downloads"),
            os.path.join(user_profile, "OneDrive"),
            r"C:\Users\Public\Music",
            r"C:\Users\Public\Videos",
        ]
        for folder in common:
            if os.path.exists(folder):
                folders.append(folder)
        # Si no existen, usar la raíz del usuario
        if not folders:
            folders.append(user_profile)
        return folders
    
    def _search_files(self, pattern, extensions=None, max_results=5):
        """
        Busca archivos recursivamente en las carpetas definidas.
        pattern: palabra a buscar (no regex)
        extensions: tupla de extensiones a filtrar (ej: ('.mp3',))
        Retorna lista de rutas absolutas.
        """
        results = []
        # Normalizar pattern a minúsculas
        pattern_lower = pattern.lower()
        for folder in self.search_folders:
            if len(results) >= max_results:
                break
            try:
                for root, dirs, files in os.walk(folder, topdown=True):
                    # Evitar carpetas del sistema muy profundas
                    dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('AppData', '$Recycle.Bin', 'System Volume Information')]
                    for file in files:
                        if extensions and not file.lower().endswith(extensions):
                            continue
                        if pattern_lower in file.lower():
                            results.append(os.path.join(root, file))
                            if len(results) >= max_results:
                                break
                    if len(results) >= max_results:
                        break
            except (PermissionError, OSError):
                continue
        return results
    
    # ==================== COMANDOS EXISTENTES (MEJORADOS) ====================
    def _open_browser(self, cmd):
        webbrowser.open("https://www.google.com")
        return "Abriendo el navegador."
    
    def _open_chrome(self, cmd):
        chrome_path = self._find_program("chrome")
        if chrome_path:
            subprocess.Popen([chrome_path])
        else:
            webbrowser.open("https://www.google.com")
        return "Abriendo Chrome."
    
    def _open_file_explorer(self, cmd):
        subprocess.Popen("explorer")
        return "Abriendo el explorador de archivos."
    
    def _open_totalc(self, cmd):
        possible_paths = [
            r"C:\Program Files\TotalCommander2015\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2016\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2017\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2018\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2019\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2020\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2021\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2022\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2023\Totalcmd.exe",
            r"C:\Program Files\TotalCommander2024\Totalcmd.exe",
            self._find_program("Totalcmd.exe")
        ]
        for path in possible_paths:
            if path and os.path.isfile(path):
                subprocess.Popen([path])
                return "Abriendo Total Commander."
        return "No encontré Total Commander en tu computadora."
    
    def _lock_pc(self, cmd):
        if os.name == 'nt':
            ctypes.windll.user32.LockWorkStation()
            return "Bloqueando la PC."
        return "No pude bloquear la computadora."
    
    def _shutdown_pc(self, cmd):
        # En lugar de solo retornar, ejecuto el apagado después de responder
        # (opcional: comentar para evitar apagado no deseado)
        # subprocess.run(["shutdown", "/s", "/t", "5"])
        return "Apagando el equipo. ¡Hasta luego!"  # Descomentar línea anterior para activar apagado real
    
    def _type_text(self, cmd):
        text = cmd.replace("escribir", "").strip()
        if not text:
            text = "Hola, esto es un texto de prueba"
        pyautogui.write(text)
        return f"Escribiendo: {text}"
    
    def _google_search(self, cmd):
        query = cmd.replace("buscar en internet", "").replace("buscar en google", "").strip()
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return f"Buscando: {query}"
        else:
            webbrowser.open("https://www.google.com")
            return "Abriendo Google."
    
    def _tell_time(self, cmd):
        now = datetime.now()
        return f"Son las {now.strftime('%I:%M %p')}."
    
    # ==================== CONTROL DE AIMP ====================
    def _aimp_command(self, argument):
        """Envía un comando a AIMP usando su argumento de línea."""
        aimp_path = self._find_aimp()
        if not aimp_path:
            return False
        try:
            # Si AIMP no está abierto, lo abrimos sin argumento primero
            if not self._is_process_running("AIMP.exe"):
                subprocess.Popen([aimp_path])
                # Esperar un momento para que arranque
                import time
                time.sleep(1)
            # Enviar comando
            subprocess.run([aimp_path, argument], check=False)
            return True
        except Exception:
            return False
    
    def _find_aimp(self):
        possible_paths = [
            r"C:\Program Files\AIMP\AIMP.exe",
            r"C:\Program Files (x86)\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2015\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2016\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2017\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2018\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2019\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2020\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2021\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2022\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2023\Tools\AIMP\AIMP.exe",
            r"C:\Program Files\TotalCommander2024\Tools\AIMP\AIMP.exe",
            self._find_program("AIMP.exe")
        ]
        for path in possible_paths:
            if path and os.path.isfile(path):
                return path
        return None
    
    def _is_process_running(self, process_name):
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == process_name:
                return True
        return False
    
    def _play_music(self, cmd):
        """Abre AIMP y da play (o solo play si ya está abierto)."""
        if self._aimp_command("/play"):
            return "Reproduciendo música en AIMP."
        # Fallback: abrir con ruta detectada
        aimp_path = self._find_aimp()
        if aimp_path:
            subprocess.Popen([aimp_path])
            # Dar tiempo y luego enviar play
            import threading
            def delayed_play():
                import time
                time.sleep(1.5)
                self._aimp_command("/play")
            threading.Thread(target=delayed_play, daemon=True).start()
            return "Abriendo AIMP y reproduciré tu música."
        return "No encontré AIMP. Por favor, instálalo en las rutas por defecto."
    
    def _open_aimp_only(self, cmd):
        aimp_path = self._find_aimp()
        if aimp_path:
            subprocess.Popen([aimp_path])
            return "Abriendo AIMP."
        return "No encontré AIMP."
    
    def _next_track(self, cmd):
        if self._aimp_command("/next"):
            return "Siguiente canción."
        return "No pude cambiar de canción. ¿AIMP está instalado?"
    
    def _prev_track(self, cmd):
        if self._aimp_command("/prev"):
            return "Canción anterior."
        return "No pudo ir a la canción anterior."
    
    def _pause_music(self, cmd):
        if self._aimp_command("/pause"):
            return "Música pausada."
        return "No se pudo pausar."
    
    def _resume_music(self, cmd):
        if self._aimp_command("/play"):
            return "Reanudando música."
        return "No se pudo reanudar."
    
    def _volume_up(self, cmd):
        # AIMP: /vol+ aumenta volumen
        if self._aimp_command("/vol+"):
            return "Subiendo volumen."
        return "No se pudo subir el volumen."
    
    def _volume_down(self, cmd):
        if self._aimp_command("/vol-"):
            return "Bajando volumen."
        return "No se pudo bajar el volumen."
    
    def _volume_max(self, cmd):
        # AIMP no tiene comando directo max, pero podemos enviar muchas veces
        for _ in range(15):
            self._aimp_command("/vol+")
        return "Volumen al máximo."
    
    def _volume_mute(self, cmd):
        # AIMP no tiene mute directo, usamos pausa como alternativa
        self._pause_music(cmd)
        return "Silenciando música."
    
    # ==================== CONTROL DE POTPLAYER ====================
    def _find_potplayer(self):
        possible_paths = [
            r"C:\Program Files\PotPlayer\PotPlayerMini64.exe",
            r"C:\Program Files (x86)\PotPlayer\PotPlayerMini.exe",
            self._find_program("PotPlayerMini64.exe"),
            self._find_program("PotPlayerMini.exe")
        ]
        for path in possible_paths:
            if path and os.path.isfile(path):
                return path
        return None
    
    def _potplayer_command(self, argument):
        """Envía comando a PotPlayer mediante argumentos de línea."""
        pp_path = self._find_potplayer()
        if not pp_path:
            return False
        try:
            # PotPlayer acepta argumentos como /play, /pause, /next, /prev, /stop
            subprocess.run([pp_path, argument], check=False)
            return True
        except:
            return False
    
    def _open_potplayer(self, cmd):
        pp_path = self._find_potplayer()
        if pp_path:
            subprocess.Popen([pp_path])
            return "Abriendo PotPlayer."
        return "No encontré PotPlayer en las rutas comunes."
    
    def _play_movie(self, cmd):
        """Abre una película buscando en la carpeta de videos (la primera encontrada)."""
        # Buscar archivos de video en Carpeta de Videos y Descargas
        results = self._search_files("", extensions=self.video_extensions, max_results=3)
        if results:
            movie_path = results[0]
            pp_path = self._find_potplayer()
            if pp_path:
                subprocess.Popen([pp_path, movie_path])
                return f"Reproduciendo {os.path.basename(movie_path)} en PotPlayer."
            else:
                # Si no hay PotPlayer, abrir con reproductor por defecto
                os.startfile(movie_path)
                return f"Abriendo {os.path.basename(movie_path)} con tu reproductor por defecto."
        return "No encontré ninguna película en tu carpeta de Videos o Descargas."
    
    def _pause_movie(self, cmd):
        if self._potplayer_command("/pause"):
            return "Pausando película."
        return "No se pudo pausar PotPlayer."
    
    def _next_movie(self, cmd):
        if self._potplayer_command("/next"):
            return "Siguiente película (si hay lista)."
        return "No se pudo avanzar."
    
    def _prev_movie(self, cmd):
        if self._potplayer_command("/prev"):
            return "Película anterior."
        return "No se pudo retroceder."
    
    # ==================== PROGRAMAS COMUNES ====================
    def _open_notepad(self, cmd):
        subprocess.Popen("notepad.exe")
        return "Abriendo Bloc de notas."
    
    def _open_calc(self, cmd):
        subprocess.Popen("calc.exe")
        return "Abriendo Calculadora."
    
    def _open_cmd(self, cmd):
        subprocess.Popen("cmd.exe")
        return "Abriendo Símbolo del sistema."
    
    def _open_control_panel(self, cmd):
        subprocess.Popen("control.exe")
        return "Abriendo Panel de control."
    
    def _open_firefox(self, cmd):
        firefox_path = self._find_program("firefox")
        if firefox_path:
            subprocess.Popen([firefox_path])
        else:
            webbrowser.open("https://www.google.com")
        return "Abriendo Firefox."
    
    # ==================== CARPETAS ESPECIALES ====================
    def _open_music_folder(self, cmd):
        music_folder = os.path.join(os.path.expanduser("~"), "Music")
        if os.path.exists(music_folder):
            os.startfile(music_folder)
            return "Abriendo carpeta de Música."
        else:
            os.startfile(os.path.expanduser("~"))
            return "No encontré la carpeta de Música, abriendo tu directorio personal."
    
    def _open_downloads_folder(self, cmd):
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        if os.path.exists(downloads):
            os.startfile(downloads)
            return "Abriendo carpeta de Descargas."
        else:
            os.startfile(os.path.expanduser("~"))
            return "No encontré Descargas, abriendo directorio personal."
    
    def _open_documents_folder(self, cmd):
        docs = os.path.join(os.path.expanduser("~"), "Documents")
        if os.path.exists(docs):
            os.startfile(docs)
            return "Abriendo Documentos."
        else:
            os.startfile(os.path.expanduser("~"))
    
    def _open_videos_folder(self, cmd):
        videos = os.path.join(os.path.expanduser("~"), "Videos")
        if os.path.exists(videos):
            os.startfile(videos)
            return "Abriendo carpeta de Videos."
        else:
            os.startfile(os.path.expanduser("~"))
    
    # ==================== BÚSQUEDA GLOBAL (EVERYTHING-LIKE) ====================
    def _search_music(self, cmd):
        """Busca música por nombre o artista (búsqueda simple en nombre de archivo)."""
        query = cmd.replace("buscar musica", "").replace("busca musica", "").strip()
        if not query:
            return "¿Qué música quieres buscar? Dímelo después de 'buscar música'."
        
        results = self._search_files(query, extensions=self.music_extensions, max_results=5)
        if results:
            # Abrir la primera canción con el reproductor por defecto
            os.startfile(results[0])
            return f"Reproduciendo {os.path.basename(results[0])}. Encontré {len(results)} resultados."
        else:
            return f"No encontré canciones con '{query}' en tus carpetas de música o documentos."
    
    def _search_video(self, cmd):
        """Busca películas por nombre."""
        query = cmd.replace("buscar pelicula", "").replace("buscar peli", "").replace("buscar video", "").strip()
        if not query:
            results = self._search_files("", extensions=self.video_extensions, max_results=3)
            if results:
                os.startfile(results[0])
                return f"Reproduciendo {os.path.basename(results[0])} (película al azar). En total hay {len(results)}."
            else:
                return "No encontré ninguna película en tu computadora."
        
        results = self._search_files(query, extensions=self.video_extensions, max_results=3)
        if results:
            os.startfile(results[0])
            return f"Reproduciendo {os.path.basename(results[0])}. Encontradas {len(results)}."
        else:
            return f"No encontré películas con '{query}'."
    
    def _search_file(self, cmd):
        """Búsqueda genérica de archivos."""
        query = cmd.replace("buscar archivo", "").replace("buscar todo", "").strip()
        if not query:
            return "¿Qué archivo deseas buscar? Ejemplo: 'buscar archivo factura'."
        
        results = self._search_files(query, extensions=None, max_results=5)
        if results:
            # Abrir el primer resultado con su programa asociado
            os.startfile(results[0])
            return f"Abriendo {os.path.basename(results[0])}. Encontré {len(results)} archivos."
        else:
            return f"No encontré ningún archivo con '{query}' en las carpetas habituales."