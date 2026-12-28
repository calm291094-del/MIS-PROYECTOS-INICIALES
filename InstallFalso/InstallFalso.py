import time
import random
import sys
import os

# --- CONFIGURACIÓN DE COLORES (ANSI ESCAPE CODES) ---
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_BLACK = "\033[40m"

# --- DATOS DEL SISTEMA ISEKAI ---
NOMBRES = [
    "Rimuru_Tempest", "Ainz_Ooal_Gown", "Kumoko", "Subaru_Natsuki", 
    "Kazuma_Sato", "Megumin", "Tanya_Degurechaff", "Diablo",
    "Anos_Voldigoad", "Cid_Kagenou", "Rudeus_Greyrat", "Satoru_Gojo"
]

HABILIDADES = [
    "Gluttony_Beelzebuth", "Death_Delay", "Appraisal_God", "Return_by_Death",
    "Steal_Archer", "Explosion_Max", "Regeneration_Lord", "Mana_Burst",
    "Shadow_Alpha", "Gate_of_Babylon", "Excalibur_Morgan", "Reality_Marble",
    "Ultimate_Skill_Ciel", "TGOALID_Passive", "Parallel_Minds", "Wisdom_Lord",
    "Pride_Ruler", "Sloth_Laziness", "Patience_Soul", "Humility_Nullify",
    "Abyss_Magic_Void", "Corrosion_Death", "Heresy_Mind", "Divinity_Engine",
    "Bear_Punch_Instakill", "Bear_Gate_Teleport", "Bear_Search_Radar",
    "Plot_Armor_Active", "Hax_Code_Injection", "World_Eclipse_Event",
    "Time_Stop_Infinite", "Wish_Upon_Star_GM", "Fallen_Down_Nuclear",
    "Cry_Of_Banshee", "Create_Greater_Item", "Perfect_Warrior_Mode",
    "Pantheon_Summon", "Space_Time_Manipulation", "Multi_Layer_Barrier",
    "Thought_Acceleration", "Universal_Sense", "Demon_Lord_Seed",
    "Veldora_Summon_System", "Megiddo_Flames", "Shub_Niggurath_Harvest"
]

EXTENSIONES = [".sys", ".dll", ".dat", ".bin", ".exe", ".kernel", ".mem", ".pak", ".asset", ".pkg"]

RUTAS = [
    "C:\\Windows\\System32\\Drivers\\Isekai\\",
    "D:\\Nazarick\\Root\\Access\\",
    "/usr/bin/skill_injection/",
    "C:\\Program Files\\Cheat_Engine\\Modules\\",
    "X:\\Void_Space\\Cache\\",
    "C:\\Isekai_System\\Rimuru_Cache\\",
    "C:\\Great_Dungeon\\Kumoko_Nest\\",
    "D:\\World_Building\\Skills_Lib\\",
    "/root/.isekai/abilities/",
    "C:\\Users\\Admin\\AppData\\Local\\GodMode\\"
]

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def escribir_lento(texto, color=Colors.WHITE, velocidad=0.04):
    """Efecto de escritura tipo hacker"""
    sys.stdout.write(color)
    for char in texto:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(velocidad)
    sys.stdout.write(Colors.RESET + "\n")

def barra_progreso(porcentaje, longitud=50):
    """Dibuja una barra de progreso en la misma línea"""
    llenado = int(longitud * porcentaje // 100)
    barra = "█" * llenado + "░" * (longitud - llenado)
    sys.stdout.write(f"\r{Colors.CYAN}[{barra}]{Colors.RESET} {Colors.BOLD}{porcentaje:05.2f}%{Colors.RESET}")
    sys.stdout.flush()

def generar_peso_falso():
    tipo = random.choice(["MB", "GB", "TB"])
    if tipo == "TB":
        peso = random.uniform(0.1, 2.0)
        return f"{peso:.2f} TB"
    elif tipo == "GB":
        peso = random.randint(100, 9999)
        return f"{peso/1024:.2f} GB"
    else:
        peso = random.randint(500, 9000)
        return f"{peso} MB"

def instalador_isekai_lento():
    contador_archivos = 0
    total_bytes = 0
    tiempo_inicio = time.time()
    
    try:
        limpiar_pantalla()
        
        # --- HEADER IMPACTANTE ---
        print(f"{Colors.RED}{Colors.BOLD}")
        print("╔══════════════════════════════════════════════════════════════════╗")
        print("║     ISEKAI OMNIPOTENCE SYSTEM - GOD MODE PATCH v∞.0              ║")
        print("║             (C) Transdimensional Software Corp.                  ║")
        print("║                WARNING: UNAUTHORIZED ACCESS DETECTED             ║")
        print("╚══════════════════════════════════════════════════════════════════╝")
        print(f"{Colors.RESET}")
        
        time.sleep(1.5)
        
        # --- FASE 1: HANDSHAKE (Más lento y detallado) ---
        escribir_lento("[SYSTEM] Iniciando protocolo de conexión con el Mundo...", Colors.YELLOW, 0.04)
        time.sleep(1.0)
        print(f"{Colors.GREEN}[✓] Conexión establecida con el Nodo Central.{Colors.RESET}")
        time.sleep(0.8)
        print(f"{Colors.GREEN}[✓] Bypass de Seguridad Divina completado.{Colors.RESET}")
        time.sleep(0.8)
        print(f"{Colors.GREEN}[✓] Firewall del Sistema Mundial desactivado.{Colors.RESET}")
        time.sleep(0.8)
        print(f"{Colors.GREEN}[✓] Acceso ROOT concedido.{Colors.RESET}")
        time.sleep(1.5)
        
        # --- FASE 2: INSTALACIÓN INFINITA ---
        print(f"\n{Colors.BLUE}{Colors.BOLD}════════════════════════════════════════════════════════════════{Colors.RESET}")
        print(f"{Colors.BLUE}{Colors.BOLD}           INICIANDO INYECCIÓN MASIVA DE HABILIDADES            {Colors.RESET}")
        print(f"{Colors.BLUE}{Colors.BOLD}════════════════════════════════════════════════════════════════{Colors.RESET}\n")
        
        # Porcentaje que oscila entre 95% y 99.99% para parecer que nunca termina
        porcentaje_base = 95.0
        
        while True:
            # Generar datos falsos
            nombre = random.choice(NOMBRES)
            skill = random.choice(HABILIDADES)
            ext = random.choice(EXTENSIONES)
            ruta = random.choice(RUTAS)
            peso = generar_peso_falso()
            
            # Calcular peso en bytes para estadísticas
            peso_bytes = random.randint(1000000, 5000000000)
            total_bytes += peso_bytes
            contador_archivos += 1
            
            # ⏱️ VELOCIDAD AJUSTADA: Pausa más larga entre archivos para realismo
            time.sleep(random.uniform(0.25, 0.55))
            
            # Calcular tiempo transcurrido
            tiempo_transcurrido = time.time() - tiempo_inicio
            horas = int(tiempo_transcurrido // 3600)
            minutos = int((tiempo_transcurrido % 3600) // 60)
            segundos = int(tiempo_transcurrido % 60)
            
            # Colorear según el tipo de habilidad
            color_log = Colors.WHITE
            if "God" in skill or "Lord" in skill or "Ultimate" in skill:
                color_log = Colors.MAGENTA
            elif "Death" in skill or "Kill" in skill or "Nuclear" in skill:
                color_log = Colors.RED
            elif "Bear" in skill or "Plot" in skill:
                color_log = Colors.YELLOW
            
            # Imprimir línea de instalación
            linea = f"[{contador_archivos:06d}] {ruta}{nombre}_{skill}{ext} ({peso})"
            print(f"{color_log}{linea}{Colors.RESET}")
            
            # Eventos aleatorios para dar realismo (menos frecuentes pero más visibles)
            evento = random.randint(1, 100)
            if evento == 1:
                print(f"\n{Colors.YELLOW}[⚠ WARNING] Colisión de almas detectada. Rerouteando energía...{Colors.RESET}")
                time.sleep(0.5)
            elif evento == 2:
                print(f"\n{Colors.RED}[⚠ CRITICAL] Sobrecarga de Maná. Estabilizando núcleo...{Colors.RESET}")
                time.sleep(0.5)
            elif evento == 3:
                print(f"\n{Colors.CYAN}[ℹ INFO] Nueva habilidad legendaria descubierta en el paquete.{Colors.RESET}")
            
            # Actualizar barra de progreso (oscila entre 95% y 99.99%)
            porcentaje_actual = porcentaje_base + random.uniform(0, 4.99)
            barra_progreso(porcentaje_actual)
            
            # ⏱️ ESTADÍSTICAS: Aparecen cada 10 archivos con pausa para leer
            if contador_archivos % 10 == 0:
                cpu = random.randint(60, 99)
                ram = random.randint(40, 95)
                red = random.randint(100, 999)
                print(f"\n{Colors.CYAN}┌─────────────────────────────────────────────────────────────┐{Colors.RESET}")
                print(f"{Colors.CYAN}│{Colors.RESET}  {Colors.BOLD}ESTADÍSTICAS DEL SISTEMA:{Colors.RESET}                                  {Colors.CYAN}│{Colors.RESET}")
                print(f"{Colors.CYAN}│{Colors.RESET}  CPU: {cpu}%  |  RAM: {ram}%  |  RED: {red} MB/s  |  HILOS: {random.randint(128, 512)}    {Colors.CYAN}│{Colors.RESET}")
                print(f"{Colors.CYAN}│{Colors.RESET}  Archivos: {contador_archivos:,}  |  Total: {total_bytes/1024/1024/1024:.2f} GB  |  Tiempo: {horas:02d}:{minutos:02d}:{segundos:02d}  {Colors.CYAN}│{Colors.RESET}")
                print(f"{Colors.CYAN}└─────────────────────────────────────────────────────────────┘{Colors.RESET}")
                time.sleep(0.8) # Pausa para que se aprecie el cuadro
            
            # Mensaje especial cada 50 archivos
            if contador_archivos % 50 == 0:
                print(f"\n{Colors.GREEN}{Colors.BOLD}[✓] Lote #{contador_archivos//50} completado. Verificando integridad de datos...{Colors.RESET}\n")
                time.sleep(1.5) # Pausa más larga en hitos importantes
            
            # Mensaje cada 200 archivos
            if contador_archivos % 200 == 0:
                escribir_lento(f"\n[SYSTEM] {contador_archivos} habilidades instaladas. El usuario se está volviendo demasiado poderoso...", Colors.YELLOW, 0.03)
                time.sleep(1.0)
            
            # Mensaje cada 500 archivos
            if contador_archivos % 500 == 0:
                print(f"\n{Colors.RED}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗{Colors.RESET}")
                print(f"{Colors.RED}{Colors.BOLD}║         [ALERTA] NIVEL DE PODER DEL USUARIO EXCEDIDO           ║{Colors.RESET}")
                print(f"{Colors.RED}{Colors.BOLD}║         Continuando instalación bajo propia responsabilidad    ║{Colors.RESET}")
                print(f"{Colors.RED}{Colors.BOLD}╚══════════════════════════════════════════════════════════════╝{Colors.RESET}\n")
                time.sleep(2.0)
                
    except KeyboardInterrupt:
        # --- MANEJO DRAMÁTICO DE INTERRUPCIÓN ---
        limpiar_pantalla()
        print(f"\n{Colors.RED}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗")
        print("║                    ¡INTERRUPCIÓN DETECTADA!                    ║")
        print("╚══════════════════════════════════════════════════════════════╝{Colors.RESET}")
        print(f"\n{Colors.RED}[FATAL ERROR] El ritual ha sido corrupto por el usuario.{Colors.RESET}")
        print(f"{Colors.RED}[SYSTEM] Purgando memoria del mundo...{Colors.RESET}")
        print(f"{Colors.RED}[SYSTEM] Revirtiendo cambios...{Colors.RESET}")
        print(f"{Colors.RED}[SYSTEM] Eliminando habilidades instaladas...{Colors.RESET}\n")
        
        for i in range(10, 0, -1):
            sys.stdout.write(f"\r{Colors.RED}▓▓▓▓▓▓▓▓▓▓ Autodestrucción en {i}... ▓▓▓▓▓▓▓▓▓▓{Colors.RESET}")
            sys.stdout.flush()
            time.sleep(0.4)
        
        print(f"\n\n{Colors.WHITE}Sistema apagado forzosamente.{Colors.RESET}")
        print(f"{Colors.YELLOW}Nota: {contador_archivos} habilidades se perdieron en el vacío.{Colors.RESET}\n")

if __name__ == "__main__":
    # Activar colores ANSI en Windows
    if os.name == 'nt':
        os.system('')
    
    instalador_isekai_lento()