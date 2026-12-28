from PIL import Image, ImageDraw, ImageFont
import os

COLORES = {
    'fondo': '#0a0a0a',
    'panel': '#111111',
    'borde': '#00ff41',
    'texto': '#ffffff',
    'acento': '#00ff41',
    'peligro': '#ff003c',
    'exito': '#00ff41',
    'alerta': '#ff9900'
}

def crear_avatar(tamano=60, texto="C"):
    """Crear avatar circular"""
    try:
        # Intentar cargar avatar existente
        if os.path.exists("assets/avatar.png"):
            avatar_img = Image.open("assets/avatar.png")
            avatar_img = avatar_img.resize((tamano, tamano))
            
            # Crear máscara circular
            mask = Image.new('L', (tamano, tamano), 0)
            draw_mask = ImageDraw.Draw(mask)
            draw_mask.ellipse([(0, 0), (tamano, tamano)], fill=255)
            
            # Aplicar máscara
            avatar_img.putalpha(mask)
            return avatar_img
    except:
        pass
    
    # Crear avatar por defecto
    avatar_img = Image.new('RGBA', (tamano, tamano), (0, 0, 0, 0))
    draw = ImageDraw.Draw(avatar_img)
    
    # Dibujar círculo
    draw.ellipse(
        [(0, 0), (tamano, tamano)],
        fill=COLORES['borde'],
        outline=COLORES['acento'],
        width=2
    )
    
    # Dibujar texto
    try:
        font = ImageFont.truetype("arial.ttf", tamano//2)
    except:
        font = ImageFont.load_default()
    
    draw.text(
        (tamano//2, tamano//2),
        texto,
        fill=COLORES['fondo'],
        font=font,
        anchor="mm"
    )
    
    return avatar_img

def crear_fondo_hacker(ancho, alto):
    """Crear fondo con efecto hacker"""
    fondo = Image.new('RGB', (ancho, alto), color=COLORES['fondo'])
    draw = ImageDraw.Draw(fondo)
    
    # Grid de fondo
    for i in range(0, alto, 20):
        draw.line([(0, i), (ancho, i)], fill='#002200', width=1)
    
    for i in range(0, ancho, 20):
        draw.line([(i, 0), (i, alto)], fill='#002200', width=1)
    
    # Texto de fondo
    try:
        font = ImageFont.truetype("consola.ttf", 10)
    except:
        font = ImageFont.load_default()
    
    textos = [
        "root@cysec:~# sudo audit -full",
        "> Scanning system...",
        "> Firewall: ACTIVE",
        "> Encryption: ENABLED",
        "> ACCESS GRANTED",
        "> USER: ADMIN",
        f"> TIME: {__import__('datetime').datetime.now().strftime('%H:%M:%S')}"
    ]
    
    for i, texto in enumerate(textos):
        y_pos = alto - 150 + i * 15
        draw.text((20, y_pos), texto, fill='#003300', font=font)
    
    return fondo

def obtener_color_estado(estado):
    """Obtener color según estado"""
    colores = {
        'activo': COLORES['exito'],
        'inactivo': COLORES['texto'],
        'error': COLORES['peligro'],
        'advertencia': COLORES['alerta'],
        'ejecutando': COLORES['acento']
    }
    return colores.get(estado.lower(), COLORES['texto'])

def formatear_bytes(bytes_size):
    """Formatear bytes a formato legible"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"