# bases/video_manager.py
import tkinter as tk
from PIL import Image, ImageTk
import cv2
import threading
import random
import time
import os
from pathlib import Path
import traceback
from queue import Queue

class SafeThread(threading.Thread):
    """Hilo seguro que captura excepciones"""
    def __init__(self, target=None, args=(), kwargs=None, *, daemon=None, name=None):
        if kwargs is None:
            kwargs = {}
        super().__init__(daemon=daemon, name=name)
        self._target = target
        self._args = args
        self._kwargs = kwargs
        self._result = None
        self._exception = None
        self._stop_event = threading.Event()
    
    def run(self):
        """Ejecuta el target de forma segura"""
        try:
            if self._target:
                self._result = self._target(*self._args, **self._kwargs)
        except Exception as e:
            self._exception = e
            print(f"❌ Error en hilo {self.name}: {e}")
            traceback.print_exc()
    
    def stop(self):
        """Solicita detener el hilo"""
        self._stop_event.set()
    
    def stopped(self):
        """Verifica si se solicitó detener"""
        return self._stop_event.is_set()

class VideoManager:
    def __init__(self, avatar_window=None):
        """
        Inicializa el gestor de videos
        """
        self.avatar_window = avatar_window
        self.video_window = None
        self.video_label = None
        self.cap = None
        self.is_playing = False
        self.video_thread = None
        self.current_behavior = None
        self.avatar_original_position = None
        self._stop_requested = False
        self._frame_queue = Queue(maxsize=10)  # Cola para frames
        
        # Comportamientos disponibles
        self.behaviors = {
            "idle": "avatar_idle.mp4",
            "walk": "avatar_camina.mp4", 
            "dance": "avatar_baila.mp4",
            "work": "avatar_tareas.mp4",
            "screen": "avatar_pantalla.mp4",
            "main": "avatar_principal.mp4",
            "dragon": "avatar_dragon.mp4",
            "fire_name": "avatar_nombreFuego.mp4",
            "notification": "avatar_notificacion.mp4",
            "spiderwoman": "avatar_spiderwoman.mp4",
            "wonderwoman": "avatar_wonderwoman.mp4",
            "zombies": "avatar_zombies.mp4"
        }
        
        # Probabilidades de comportamiento
        self.behavior_probabilities = {
            "idle": 0.15,
            "walk": 0.13,
            "dance": 0.12,
            "work": 0.12,
            "screen": 0.10,
            "main": 0.10,
            "dragon": 0.08,
            "fire_name": 0.08,
            "notification": 0.06,
            "spiderwoman": 0.03,
            "wonderwoman": 0.02,
            "zombies": 0.01
        }
        
        # Mensajes asociados
        self.behavior_messages = {
            "idle": "💭 *momento de reflexión* Como un slime en reposo...",
            "walk": "🚶‍♀️ *paseando* Explorando como un prota de isekai...",
            "dance": "💃 ¡A bailar! Con ritmo de opening de anime...",
            "work": "📝 *modo productivo* Como Ainz planificando su reino...",
            "screen": "👀 *observando* Analizando datos como un NPC sabio...",
            "main": "✨ *en mi elemento* Café, anime y buena vibra...",
            "dragon": "🐉 ¡Un dragón aparece! Como en esos isekais épicos...",
            "fire_name": "🔥 *nombre en llamas* ¡Poder ígneo activado!",
            "notification": "🔔 *sonido de notificación* ¡Nuevo capítulo!",
            "spiderwoman": "🕷️ ¡Spider-Woman! Cameo de otro universo.",
            "wonderwoman": "🦸‍♀️ ¡Wonder Woman! La esencia de una heroína.",
            "zombies": "🧟 ¡Zombies! Cardio y Double Tap."
        }
        
        # Tamaño del video
        self.video_size = (100, 100)
        
        # Lock para sincronización
        self._lock = threading.Lock()
    
    def set_video_dir(self, video_dir):
        """Establece el directorio de videos."""
        self.video_dir = video_dir
        # Verificar videos disponibles
        missing_videos = []
        for behavior, filename in self.behaviors.items():
            video_path = self.video_dir / filename
            if not video_path.exists():
                missing_videos.append(filename)
        if missing_videos:
            print(f"⚠️ Faltan {len(missing_videos)} videos")
    
    def get_random_behavior(self):
        """Selecciona comportamiento aleatorio"""
        behaviors = list(self.behaviors.keys())
        probabilities = [self.behavior_probabilities.get(b, 0.01) for b in behaviors]
        return random.choices(behaviors, weights=probabilities, k=1)[0]
    
    def _hide_avatar_before_video(self):
        """Oculta el avatar antes de mostrar video - VERSIÓN CORREGIDA"""
        try:
            if self.avatar_window and hasattr(self.avatar_window, 'is_visible'):
                # Guardar posición original
                if hasattr(self.avatar_window, 'get_position'):
                    self.avatar_original_position = self.avatar_window.get_position()
                
                # Ocultar usando el método del avatar_window
                if hasattr(self.avatar_window, 'hide'):
                    self.avatar_window.hide()
                    print("✅ Avatar ocultado para video")
                    return True
        except Exception as e:
            print(f"❌ Error ocultando avatar: {e}")
        return False
    
    def _show_avatar_after_video(self):
        """Muestra el avatar después del video - FORZADO en hilo principal"""
        try:
            if self.avatar_window and hasattr(self.avatar_window, 'show'):
                # FORZAR ejecución en el hilo principal usando after
                if hasattr(self.avatar_window, 'window') and self.avatar_window.window:
                    self.avatar_window.window.after(0, self.avatar_window.show)
                    print("✅ Avatar mostrado después del video (programado)")
                else:
                    self.avatar_window.show()
                    print("✅ Avatar mostrado después del video (directo)")
                return True
        except Exception as e:
            print(f"❌ Error mostrando avatar: {e}")
            # Intentar recuperación forzada
            try:
                if self.avatar_window:
                    self.avatar_window.window.deiconify()
                    self.avatar_window.is_visible = True
                    print("🔄 Avatar recuperado por método alternativo")
            except:
                pass
        return False
    
    def play_behavior(self, behavior_name, duration=5):
        """
        Reproduce un video de comportamiento específico
        """
        # Verificar si ya hay un video reproduciéndose
        with self._lock:
            if self.is_playing:
                print("⚠️ Video en reproducción, esperando...")
                return False
            
            # Verificar comportamiento
            if behavior_name not in self.behaviors:
                print(f"❌ Comportamiento '{behavior_name}' no existe")
                return False
            
            video_file = self.behaviors[behavior_name]
            video_path = self.video_dir / video_file
            
            # Verificar archivo
            if not video_path.exists():
                print(f"❌ Archivo no encontrado: {video_path}")
                return False
            
            # Detener reproducción anterior
            self._safe_stop()
            
            # Ocultar avatar
            avatar_hidden = self._hide_avatar_before_video()
            if not avatar_hidden:
                print("⚠️ No se pudo ocultar el avatar")
                return False
            
            # Crear ventana de video
            self._create_video_window()
            
            # Posicionar ventana
            self._position_video_window()
            
            # Iniciar reproducción
            self.current_behavior = behavior_name
            self.is_playing = True
            self._stop_requested = False
            
            # Crear y empezar hilo de reproducción
            self.video_thread = SafeThread(
                target=self._video_playback_loop,
                args=(str(video_path), duration),
                daemon=True,
                name=f"Video_{behavior_name}"
            )
            self.video_thread.start()
                        
            return True
    
    def _create_video_window(self):
        """Crea la ventana para mostrar el video"""
        try:
            # Crear nueva ventana Toplevel
            self.video_window = tk.Toplevel()
            self.video_window.title("Ania Video")
            self.video_window.overrideredirect(True)
            self.video_window.attributes('-topmost', True)
            self.video_window.attributes('-alpha', 1.0)
            self.video_window.configure(bg='black')
            
            # Tamaño fijo
            self.video_window.geometry("100x100")
            
            # Label para el video
            self.video_label = tk.Label(self.video_window, bg='black')
            self.video_label.pack(fill=tk.BOTH, expand=True)
            
            # Cerrar al hacer clic
            self.video_label.bind('<Button-1>', lambda e: self._safe_stop())
            
        except Exception as e:
            print(f"❌ Error creando ventana de video: {e}")
    
    def _position_video_window(self):
        """Posiciona la ventana de video"""
        try:
            # Usar posición del avatar o posición por defecto
            if self.avatar_original_position:
                x, y = self.avatar_original_position
                self.video_window.geometry(f"+{x}+{y}")
            else:
                # Posición por defecto (esquina superior derecha)
                screen_width = self.video_window.winfo_screenwidth()
                self.video_window.geometry(f"+{screen_width-120}+50")
        except:
            pass
    
    def _video_playback_loop(self, video_path, max_duration):
        """Bucle principal de reproducción de video"""
        cap = None
        try:
            # Abrir video con OpenCV
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"❌ No se puede abrir video: {video_path}")
                self._schedule_cleanup()
                return
            
            # Obtener propiedades del video
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 30
            
            frame_delay = 1.0 / fps
            start_time = time.time()
            
            # Bucle de reproducción
            while self.is_playing and not self._stop_requested:
                # Verificar duración máxima
                if max_duration > 0 and (time.time() - start_time) >= max_duration:
                    break
                
                # Leer frame
                ret, frame = cap.read()
                if not ret:
                    break  # Fin del video
                if self._stop_requested:
                    break

                
                # Procesar frame
                frame = cv2.resize(frame, self.video_size)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Convertir a formato Tkinter
                img = Image.fromarray(frame_rgb)
                imgtk = ImageTk.PhotoImage(image=img)
                
                # Actualizar en el hilo principal
                if self.video_window and self.video_label:
                    try:
                        self.video_window.after(0, self._update_video_frame, imgtk)
                    except:
                        break
                
                # Control de FPS
                time.sleep(frame_delay)
            
        except Exception as e:
            print(f"❌ Error en reproducción de video: {e}")
            traceback.print_exc()
        finally:
            # Liberar recursos
            if cap:
                cap.release()
            
            # Limpiar
            self._schedule_cleanup()
    
    def _update_video_frame(self, imgtk):
        """Actualiza el frame en la ventana"""
        if self.video_label and self.video_window:
            try:
                if self.video_label.winfo_exists():
                    self.video_label.configure(image=imgtk)
                    self.video_label.image = imgtk  # Mantener referencia
            except:
                pass
    
    def _schedule_cleanup(self):
        """Programa la limpieza después del video"""
        # Usar after para ejecutar en el hilo principal de Tkinter
        if self.video_window:
            try:
                self.video_window.after(0, self._perform_cleanup)
            except:
                self._perform_cleanup()
        else:
            self._perform_cleanup()
    
    def _perform_cleanup(self):
        """Realiza limpieza después del video - VERSIÓN CORREGIDA (espera a que termine)"""
        try:
            print("🧹 Iniciando limpieza de video...")
        
            # PRIMERO: Cerrar ventana de video
            if self.video_window:
                try:
                    self.video_window.destroy()
                    print("🗑️ Ventana de video destruida")
                except:
                    pass
                finally:
                    self.video_window = None
                    self.video_label = None
        
            # ESPERAR un momento para que la ventana se cierre realmente
            import time
            time.sleep(0.2)
        
            # AHORA SÍ: mostrar el avatar
            self._show_avatar_after_video()
        
            # FORZAR que el avatar esté encima (evitar que quede debajo)
            if self.avatar_window and hasattr(self.avatar_window, 'window'):
                try:
                    self.avatar_window.window.lift()
                    self.avatar_window.window.attributes('-topmost', True)
                    self.avatar_window.window.attributes('-topmost', False)  # Reset después de traer al frente
                    print("✅ Avatar traído al frente")
                except:
                    pass
        
            # Resetear estado
            self.is_playing = False
            self.current_behavior = None
            self._stop_requested = False
        
            print("✅ Limpieza de video completada")
        
        except Exception as e:
            print(f"❌ Error en limpieza: {e}")
            traceback.print_exc()
    
    def _safe_stop(self):
        """Detiene la reproducción de forma segura"""
        if not self.is_playing:
            return
        
        print("⏹️ Deteniendo video...")
        self._stop_requested = True
        self.is_playing = False
        self._schedule_cleanup()
    
    def play_random(self, duration=5):
        """Reproduce un video aleatorio"""
        behavior = self.get_random_behavior()
        success = self.play_behavior(behavior, duration)
        return behavior if success else None
    
    def stop(self):
        """Alias para _safe_stop"""
        self._safe_stop()
    
    def is_active(self):
        """Verifica si hay video activo"""
        return self.is_playing
    
    def get_available_behaviors(self):
        """Obtiene comportamientos disponibles"""
        return list(self.behaviors.keys())

    def ensure_avatar_visible(self):
        """Forzar que el avatar sea visible - método de emergencia"""
        try:
            if self.avatar_window:
                # Verificar el estado actual de la ventana
                if hasattr(self.avatar_window, 'window') and self.avatar_window.window:
                    # Si la ventana está withdraw, mostrarla
                    if not self.avatar_window.window.winfo_viewable():
                        print("🔄 Avatar no visible, restaurando...")
                        self.avatar_window.window.after(0, self.avatar_window.show)
                        return True
            return False
        except Exception as e:
            print(f"❌ Error en ensure_avatar_visible: {e}")
            return False