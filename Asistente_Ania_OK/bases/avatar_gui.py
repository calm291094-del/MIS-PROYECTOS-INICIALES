"""
bases/avatar_gui.py

Ventana del avatar - VERSIÓN CORREGIDA (sin bloqueos)
"""

import tkinter as tk
from PIL import Image, ImageTk, ImageDraw
import random
import threading
import time

class AvatarWindow:
    """
    Ventana flotante del avatar con burbuja de mensajes
    """

    def __init__(self, avatar_image, bubble_image, on_drag=None, on_click=None, master=None):
        """
        Inicializar ventana del avatar
        
        Args:
            avatar_image: Ruta a la imagen del avatar
            bubble_image: Ruta a la imagen de la burbuja
            on_drag: Callback al arrastrar
            on_click: Callback al hacer clic derecho
            master: Ventana padre
        """
        self.master = master

        # Crear ventana
        self.window = tk.Toplevel(master)
        self.window.title("Ania")
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        self.window.attributes('-transparentcolor', 'white')
        self.window.attributes('-alpha', 0.9)
        self.window.configure(bg='white')

        # Variables de control
        self.is_visible = True
        self.is_sleeping = False
        self.is_wandering = False
        self.current_message = ""
        self.message_timer = None
        self.bubble_hide_timer = None
        self.bubble_visible = False
        self.bubble = None
        self.bubble_text = None
        
        # Variables para arrastre
        self.drag_data = {"x": 0, "y": 0, "dragging": False}
        self.on_drag_callback = on_drag
        self.on_click_callback = on_click

        # Cargar imágenes
        self.avatar_img = None
        self.bubble_img = None
        self._load_images(avatar_image, bubble_image)

        # Canvas
        self.canvas = tk.Canvas(self.window, width=100, height=100,
                                bg='white', highlightthickness=0)
        self.canvas.pack()

        # Avatar
        self.avatar = self.canvas.create_image(50, 50, image=self.avatar_img)

        # Posición inicial (esquina superior derecha)
        screen_width = self.window.winfo_screenwidth()
        self.window.geometry(f"100x100+{screen_width-150}+50")

        # Eventos
        self._bind_events()

        # Comportamientos
        self.running_behaviors = True
        self.behaviors_thread = None

        # Iniciar comportamientos aleatorios
        self.start_random_behaviors()

        print("✅ AvatarWindow inicializada")

    def _load_images(self, avatar_path, bubble_path):
        """Cargar imágenes o crear por defecto"""
        try:
            img = Image.open(avatar_path)
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            self.avatar_img = ImageTk.PhotoImage(img)
        except:
            # Crear avatar por defecto
            img = Image.new('RGBA', (100, 100), (255, 255, 255, 0))
            draw = ImageDraw.Draw(img)
            # Cara
            draw.ellipse([10, 10, 90, 90], fill=(255, 182, 193, 255))
            # Ojos
            draw.ellipse([30, 30, 45, 45], fill='white')
            draw.ellipse([55, 30, 70, 45], fill='white')
            draw.ellipse([33, 33, 42, 42], fill=(135, 206, 235, 255))
            draw.ellipse([58, 33, 67, 42], fill=(135, 206, 235, 255))
            # Boca
            draw.arc([30, 50, 70, 80], 0, 180, fill=(220, 20, 60, 255), width=3)
            self.avatar_img = ImageTk.PhotoImage(img)

        try:
            img = Image.open(bubble_path)
            img = img.resize((200, 100), Image.Resampling.LANCZOS)
            self.bubble_img = ImageTk.PhotoImage(img)
        except:
            # Crear burbuja por defecto
            img = Image.new('RGBA', (200, 100), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.ellipse([10, 10, 190, 90], fill=(255, 255, 255, 230),
                        outline=(200, 200, 200, 255), width=2)
            draw.polygon([(100, 85), (115, 100), (85, 100)],
                        fill=(255, 255, 255, 230))
            self.bubble_img = ImageTk.PhotoImage(img)

    def _bind_events(self):
        """Bindear eventos al avatar"""
        self.canvas.tag_bind(self.avatar, '<Button-3>', self._on_right_click)
        self.canvas.tag_bind(self.avatar, '<Button-1>', self._start_drag)
        self.canvas.tag_bind(self.avatar, '<B1-Motion>', self._drag)
        self.canvas.tag_bind(self.avatar, '<ButtonRelease-1>', self._stop_drag)
        self.canvas.tag_bind(self.avatar, '<Double-Button-1>', self._on_double_click)

    def _start_drag(self, event):
        """Iniciar arrastre"""
        self.drag_data["x"] = event.x_root - self.window.winfo_x()
        self.drag_data["y"] = event.y_root - self.window.winfo_y()
        self.drag_data["dragging"] = True

    def _drag(self, event):
        """Arrastrar - VERSIÓN CORREGIDA"""
        if not self.drag_data["dragging"]:
            return

        # Calcular nueva posición
        x = event.x_root - self.drag_data["x"]
        y = event.y_root - self.drag_data["y"]

        # Limitar a la pantalla
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        window_width = self.window.winfo_width()
        window_height = self.window.winfo_height()

        x = max(0, min(x, screen_width - window_width))
        y = max(0, min(y, screen_height - window_height))

        # Mover ventana
        self.window.geometry(f"+{x}+{y}")

    def _stop_drag(self, event):
        """Detener arrastre - VERSIÓN CORREGIDA"""
        if self.drag_data["dragging"]:
            self.drag_data["dragging"] = False
            # Llamar callback si existe
            if self.on_drag_callback:
                x = self.window.winfo_x()
                y = self.window.winfo_y()
                self.on_drag_callback(x, y)

    def _on_right_click(self, event):
        """Clic derecho - mostrar menú"""
        if self.on_click_callback:
            self.on_click_callback()

    def _on_double_click(self, event):
        """Doble clic - saltar"""
        self.jump()

    # ==================== MÉTODOS DE BURBUJA ====================
    def show_message(self, message, duration=5000):
        """Mostrar mensaje en burbuja - VERSIÓN SEGURA"""
        self.current_message = message
    
        # ✅ Programar en el hilo principal
        def _show():
            if self.bubble is None:
                self._create_bubble()
        
            if self.bubble_text:
                self.canvas.itemconfig(self.bubble_text, text=message, state='normal')
                self.canvas.tag_raise(self.bubble)
                self.canvas.tag_raise(self.bubble_text)
                self.bubble_visible = True
    
        self.window.after(0, _show)
    
        # Cancelar timer anterior
        if self.message_timer:
            self.window.after_cancel(self.message_timer)
    
        # Programar ocultamiento
        self.message_timer = self.window.after(duration, self._hide_message)

    def _create_bubble(self):
        """Crear burbuja de diálogo"""
        # Cambiar tamaño de ventana
        self.window.geometry("250x200")
        self.canvas.config(width=250, height=200)

        # Crear burbuja
        self.bubble = self.canvas.create_image(125, 50, image=self.bubble_img)
        self.bubble_text = self.canvas.create_text(
            125, 50, text="",
            width=180, fill="black",
            font=("Arial", 10),
            justify=tk.CENTER,
            state='hidden'
        )
        # Mover avatar hacia abajo
        self.canvas.coords(self.avatar, 125, 150)

    def _hide_message(self):
        """Ocultar mensaje - VERSIÓN SEGURA"""
        if self.bubble_text:
            self.canvas.itemconfig(self.bubble_text, state='hidden')
        self.current_message = ""
    
        # Programar remoción
        if self.bubble_hide_timer:
            self.window.after_cancel(self.bubble_hide_timer)
    
        self.bubble_hide_timer = self.window.after(1000, self._remove_bubble)

    def _remove_bubble(self):
        """Remover burbuja completamente"""
        if self.bubble is not None:
            self.canvas.delete(self.bubble)
            self.canvas.delete(self.bubble_text)
            self.bubble = None
            self.bubble_text = None
            self.bubble_visible = False

            # Restaurar tamaño
            self.window.geometry("100x100")
            self.canvas.config(width=100, height=100)
            self.canvas.coords(self.avatar, 50, 50)

    # ==================== MÉTODOS DE CONTROL ====================

    def show(self):
        """Mostrar ventana - VERSIÓN ROBUSTA"""
        try:
            if not self.window.winfo_exists():
                print("⚠️ No se puede mostrar: ventana no existe")
                return
        
            self.window.deiconify()
            self.window.lift()  # Traer al frente
            self.window.focus_force()  # Forzar foco (opcional)
            self.is_visible = True
            print("👁️ Avatar mostrado (visible=True)")
        
            # Forzar actualización de la ventana
            self.window.update_idletasks()
        except Exception as e:
            print(f"❌ Error mostrando avatar: {e}")

    def hide(self):
        """Ocultar ventana - VERSIÓN ROBUSTA"""
        try:
            if not self.window.winfo_exists():
                return
        
            self.window.withdraw()
            self.is_visible = False
            print("👁️ Avatar ocultado (visible=False)")
        except Exception as e:
            print(f"❌ Error ocultando avatar: {e}")

    def _hide_avatar_before_video(self):
        """Oculta el avatar antes de mostrar video - VERSIÓN ROBUSTA"""
        try:
            if self.avatar_window:
                # Guardar posición original
                if hasattr(self.avatar_window, 'get_position'):
                    self.avatar_original_position = self.avatar_window.get_position()
                    print(f"📍 Posición guardada: {self.avatar_original_position}")
            
                # Ocultar usando after para asegurar hilo principal
                if hasattr(self.avatar_window, 'window') and self.avatar_window.window:
                    self.avatar_window.window.after(0, self.avatar_window.hide)
                    print("✅ Avatar ocultado para video (programado)")
                elif hasattr(self.avatar_window, 'hide'):
                    self.avatar_window.hide()
                    print("✅ Avatar ocultado para video (directo)")
                return True
        except Exception as e:
            print(f"❌ Error ocultando avatar: {e}")
        return False

    def set_opacity(self, opacity):
        """Establecer opacidad"""
        try:
            self.window.attributes('-alpha', opacity)
        except:
            pass

    def get_position(self):
        """Obtener posición actual"""
        return self.window.winfo_x(), self.window.winfo_y()

    def set_position(self, x, y):
        """Establecer posición"""
        self.window.geometry(f"+{x}+{y}")

    # ==================== COMPORTAMIENTOS ====================
    def jump(self):
        """Animación de salto - CORREGIDA (usa after en lugar de time.sleep)"""
        def _jump_animation(steps=10, dy=-5):
            if steps <= 0:
                # Terminó el salto hacia arriba, ahora baja
                self._jump_down_animation(10, 5)
                return
        
            self.canvas.move(self.avatar, 0, dy)
            self.window.after(20, lambda: _jump_animation(steps - 1, dy))
    
        def _jump_down_animation(steps, dy=5):
            if steps <= 0:
                return
            self.canvas.move(self.avatar, 0, dy)
            self.window.after(20, lambda: _jump_down_animation(steps - 1, dy))
    
        # Iniciar animación en el hilo principal
        self.window.after(0, lambda: _jump_animation(10, -5))

    def dance(self):
        """Animación de baile - CORREGIDA"""
        def _dance_step(steps=5, angle=10):
            if steps <= 0:
                return
        
            self.canvas.move(self.avatar, angle, 0)
            # Cambiar dirección para el siguiente paso
            next_angle = -angle if angle > 0 else abs(angle)
            self.window.after(100, lambda: _dance_step(steps - 1, next_angle))
    
        self.window.after(0, lambda: _dance_step(5, 10))

    def destroy(self):
        """Destruir ventana"""
        self.running_behaviors = False
        try:
            self.window.destroy()
        except:
            pass

    def start_random_behaviors(self):
        """Iniciar comportamientos aleatorios (ejecutado desde hilo principal)"""
        if not self.behaviors_thread or not self.behaviors_thread.is_alive():
            self.behaviors_thread = threading.Thread(target=self._random_behaviors, daemon=True)
            self.behaviors_thread.start()

    def _random_behaviors(self):
        """Ejecutar comportamientos aleatorios (se ejecuta en hilo secundario)"""
        import random
        import time

        behaviors = [self._random_move, self._show_random_message_safe]

        while self.running_behaviors:
            try:
                if not self.is_sleeping and not self.is_wandering and self.is_visible:
                    if random.random() < 0.3:
                        behavior = random.choice(behaviors)
                        # ✅ PROGRAMAR en el hilo principal usando 'after'
                        self.window.after(0, behavior)
            
                time.sleep(random.uniform(10, 30))
            except Exception as e:
                print(f"Error en comportamientos aleatorios: {e}")
                break

    def _show_random_message_safe(self):
        """Mostrar mensaje aleatorio de forma segura (programado en el hilo principal)"""
        import random
    
        messages = [
            "¡Hola! 😊",
            "¿Cómo estás?",
            "¡Es un lindo día! ☀️",
            "¿Necesitas algo?",
            "¡Recuerda tomar agua! 💧",
            "¡A descansar la vista! 👀",
            "¿En qué puedo ayudarte?",
            "*sorbo de café* ☕",
            "¡Waku waku! ✨"
        ]
    
        if not self.current_message and not self.is_sleeping:
            message = random.choice(messages)
            # Programar en el hilo principal usando after
            self.window.after(0, lambda: self.show_message(message, 3000))

    def _random_move(self):
        """Movimiento aleatorio pequeño - AHORA SEGURO"""
        if self.is_wandering:
            return
    
        import random
    
        dx = random.randint(-20, 20)
        dy = random.randint(-20, 20)
        x = self.window.winfo_x() + dx
        y = self.window.winfo_y() + dy
    
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = max(0, min(x, screen_width - self.window.winfo_width()))
        y = max(0, min(y, screen_height - self.window.winfo_height()))
    
        # ✅ Esto ya se ejecuta en el hilo principal gracias al 'after(0)'
        self.window.geometry(f"+{x}+{y}")
    
    def _show_random_message(self):
        """Mostrar mensaje aleatorio"""
        messages = [
            "¡Hola! 😊",
            "¿Cómo estás?",
            "¡Es un lindo día! ☀️",
            "¿Necesitas algo?",
            "¡Recuerda tomar agua! 💧",
            "¡A descansar la vista! 👀",
            "¿En qué puedo ayudarte?",
            "*sorbo de café* ☕",
            "¡Waku waku! ✨"
        ]
        
        if not self.current_message and not self.is_sleeping:  # Solo si no hay mensaje actual
            message = random.choice(messages)
            self.show_message(message, 3000)