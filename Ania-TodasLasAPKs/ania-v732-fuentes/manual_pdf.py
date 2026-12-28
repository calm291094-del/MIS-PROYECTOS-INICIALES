#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  MANUAL COMPLETO DE ANIA v7.32 — cuerpo del PDF (ReportLab)
#  Paleta: Template 07 Crystal Blue (fija, del sistema de portadas)
#  Idioma: español · sin emoji (seguridad de glifos) · TOC automático
# ═══════════════════════════════════════════════════════════════════
import os, sys, hashlib

PDF_SKILL_DIR = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(PDF_SKILL_DIR, 'scripts'))

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                Table, TableStyle, KeepTogether, CondPageBreak)

# ── fuentes (solo las permitidas) ──
FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('NotoSerifSC', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-Bold', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Bold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans', f'{FONT_DIR}/truetype/dejavu/DejaVuSansMono.ttf'))
registerFontFamily('NotoSerifSC', normal='NotoSerifSC', bold='NotoSerifSC-Bold')
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
registerFontFamily('DejaVuSans', normal='DejaVuSans', bold='DejaVuSans')

from pdf import install_font_fallback
install_font_fallback()

# ── paleta fija del Template 07 (cuerpo azul claro) ──
PAGE_BG      = colors.HexColor('#f5f8fc')
SECTION_BG   = colors.HexColor('#edf2f9')
CARD_BG      = colors.HexColor('#e4ecf5')
TABLE_STRIPE = colors.HexColor('#eef3fa')
HEADER_FILL  = colors.HexColor('#1a4a7a')
BORDER       = colors.HexColor('#c0d0e2')
ACCENT       = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED   = colors.HexColor('#5a7a96')

SALIDA = '/home/z/my-project/scripts/ania_v732/pdf/cuerpo.pdf'

# ── estilos ──
def ps(nombre, **kw):
    base = dict(fontName='FreeSerif', fontSize=10.5, leading=16.5,
                textColor=TEXT_PRIMARY, alignment=TA_JUSTIFY, spaceAfter=8)
    base.update(kw)
    return ParagraphStyle(name=nombre, **base)

st_h1   = ps('H1', fontSize=19, leading=25, fontName='FreeSerif-Bold',
             textColor=HEADER_FILL, alignment=TA_LEFT, spaceBefore=18, spaceAfter=10)
st_h2   = ps('H2', fontSize=14, leading=20, fontName='FreeSerif-Bold',
             textColor=HEADER_FILL, alignment=TA_LEFT, spaceBefore=14, spaceAfter=8)
st_body = ps('Body')
st_lead = ps('Lead', fontSize=11.5, leading=18, textColor=TEXT_MUTED, alignment=TA_LEFT)
st_bul  = ps('Bullet', alignment=TA_LEFT, leftIndent=14, bulletIndent=4, spaceAfter=5)
st_cap  = ps('Caption', fontSize=8.5, leading=12, textColor=TEXT_MUTED,
             alignment=TA_CENTER, spaceBefore=3, spaceAfter=6)
st_th   = ps('TH', fontSize=9.5, leading=13, fontName='FreeSerif-Bold',
             textColor=colors.white, alignment=TA_CENTER, spaceAfter=0)
st_td   = ps('TD', fontSize=9.5, leading=13, alignment=TA_LEFT, spaceAfter=0)
st_tdc  = ps('TDc', fontSize=9.5, leading=13, alignment=TA_CENTER, spaceAfter=0)
st_stat = ps('Stat', fontSize=21, leading=25, fontName='FreeSerif-Bold',
             textColor=ACCENT, alignment=TA_CENTER, spaceAfter=0)
st_statl = ps('StatL', fontSize=8.5, leading=11, textColor=TEXT_MUTED,
              alignment=TA_CENTER, spaceAfter=0)
st_quote = ps('Quote', fontName='FreeSerif-Italic', textColor=TEXT_MUTED,
              alignment=TA_LEFT, leftIndent=24, borderPadding=6)

ANCHO = A4[0] - 2 * inch

def h1(texto, nivel=0):
    key = 'h_' + hashlib.md5(texto.encode()).hexdigest()[:8]
    p = Paragraph('<a name="%s"/>%s' % (key, texto), st_h1)
    p.bookmark_name = key
    p.bookmark_level = nivel
    p.bookmark_text = texto
    p.bookmark_key = key
    return p

def h2(texto):
    key = 'h_' + hashlib.md5(texto.encode()).hexdigest()[:8]
    p = Paragraph('<a name="%s"/><b>%s</b>' % (key, texto), st_h2)
    p.bookmark_name = key
    p.bookmark_level = 1
    p.bookmark_text = texto
    p.bookmark_key = key
    return p

def cuerpo(t): return Paragraph(t, st_body)
def bullet(t): return Paragraph('•  ' + t, st_bul)

def tabla(cols_ratios, cabecera, filas, caption=None, centro=None):
    centro = centro or []
    anchos = [r * ANCHO for r in cols_ratios]
    data = [[Paragraph('<b>%s</b>' % c, st_th) for c in cabecera]]
    for fila in filas:
        fila_p = []
        for j, celda in enumerate(fila):
            st = st_tdc if j in centro else st_td
            fila_p.append(Paragraph(str(celda), st))
        data.append(fila_p)
    t = Table(data, colWidths=anchos, hAlign='CENTER', repeatRows=1)
    estilo = [
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
        ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        estilo.append(('BACKGROUND', (0, i), (-1, i),
                       TABLE_STRIPE if i % 2 else colors.white))
    t.setStyle(TableStyle(estilo))
    salida = [Spacer(1, 10), t]
    if caption:
        salida += [Paragraph(caption, st_cap), Spacer(1, 8)]
    else:
        salida += [Spacer(1, 10)]
    return salida

def callout(fila_stats):
    celdas = []
    for valor, etiqueta in fila_stats:
        celdas.append(Table(
            [[Paragraph('<b>%s</b>' % valor, st_stat)],
             [Paragraph(etiqueta, st_statl)]],
            colWidths=[(ANCHO - 12 * (len(fila_stats) - 1)) / len(fila_stats)]))
    for c in celdas:
        c.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1, ACCENT),
            ('TOPPADDING', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
    caja = Table([celdas], colWidths=[ANCHO / len(fila_stats)] * len(fila_stats),
                 hAlign='CENTER')
    caja.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                              ('LEFTPADDING', (0, 0), (-1, -1), 4),
                              ('RIGHTPADDING', (0, 0), (-1, -1), 4)]))
    return [Spacer(1, 6), caja, Spacer(1, 12)]

# ═══════════════ TOC gate: el documento SÍ lleva índice ═══════════════
from reportlab.platypus.tableofcontents import TableOfContents

class TocDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, 'bookmark_name'):
            nivel = getattr(flowable, 'bookmark_level', 0)
            texto = getattr(flowable, 'bookmark_text', '')
            key = getattr(flowable, 'bookmark_key', '')
            self.notify('TOCEntry', (nivel, texto, self.page, key))

doc = TocDocTemplate(SALIDA, pagesize=A4,
                     leftMargin=inch, rightMargin=inch,
                     topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                     title='Ania v7.32 - Manual completo',
                     author='Z.ai', creator='Z.ai',
                     subject='Manual de la suite Ania: asistente personal, inventario, musica, video y notas')

ALTO_UTIL = A4[1] - 1.8 * inch
story = []

# ── índice ──
story.append(Paragraph('<b>Contenido</b>', ps('TocT', fontSize=18, leading=24,
             fontName='FreeSerif-Bold', textColor=HEADER_FILL, alignment=TA_LEFT)))
story.append(Spacer(1, 12))
toc = TableOfContents()
toc.levelStyles = [
    ParagraphStyle(name='TOC1', fontName='FreeSerif-Bold', fontSize=11.5,
                   leading=18, leftIndent=6, textColor=TEXT_PRIMARY),
    ParagraphStyle(name='TOC2', fontName='FreeSerif', fontSize=10.5,
                   leading=15, leftIndent=26, textColor=TEXT_MUTED),
]
story.append(toc)
story.append(PageBreak())

# ═══════════════ 1 · Qué es Ania ═══════════════
story.append(h1('1. Qué es Ania y qué la hace distinta'))
story.append(Paragraph(
    'Ania no es una aplicación más del teléfono: es una asistente personal completa que vive '
    'en tu móvil y que está diseñada desde el primer día para funcionar sin internet. En un país '
    'donde la conexión llega y va, esa decisión lo define todo: el cerebro conversacional, el '
    'inventario del negocio, la música, los vídeos y las notas no dependen de ningún servidor '
    'externo. Cuando hay wifi, Ania aprovecha para sincronizar su conocimiento con tu repositorio '
    'de GitHub; cuando no lo hay, sigue respondiendo, aprendiendo y organizando tu vida exactamente '
    'igual.', st_lead))
story.append(cuerpo(
    'La versión 7.32 consolida la idea que guía todo el proyecto: que no necesites cinco '
    'aplicaciones diferentes para cinco tareas distintas. Antes de esta versión ya tenía agenda, '
    'memoria permanente, metas, alarmas, juegos, documentos de estudio, diccionario, enciclopedia, '
    'visión por cámara, voz natural y un Guardián de seguridad propio. Con la 7.32 se suman tres '
    'módulos que completan el círculo del día a día: un reproductor de música con la filosofía de '
    'AIMP, un reproductor de vídeo con la comodidad de MX Player y un gestor de notas con la '
    'practicidad de las apps de notas clásicas. Los tres están conectados a su conversación: '
    'le hablas y obedecen, le preguntas y te contesta con los datos que tienen guardados.'))
story.append(cuerpo(
    'Esta edición también deja atrás el peso muerto. El modelo neuronal GGUF de 100 megas que '
    'viajaba dentro del paquete se eliminó por completo (su módulo web y su motor incluidos), '
    'con lo que la aplicación quedó en un tamaño ligero sin perder ninguna función: el lenguaje '
    'estadístico propio, entrenado en vivo con el corpus de Ania, cubre la charla abierta y el '
    'resto del cerebro funciona igual que siempre.'))
story.extend(callout([
    ('89,8 MB', 'tamaño de la APK (antes 197 MB)'),
    ('-54 %', 'menos peso que la v7.30'),
    ('42', 'versionCode · instalación APKLIS'),
    ('100 %', 'offline, sin cuentas ni servidores'),
]))

story.append(h2('1.1. La arquitectura en un vistazo'))
story.append(cuerpo(
    'La interfaz es una página web local que el teléfono abre dentro de un WebView, y cada '
    'capacidad vive en un módulo JavaScript propio. Los módulos que necesitan tocar el hardware '
    'del teléfono (biblioteca de música, vídeos del dispositivo, exportación de archivos) hablan '
    'con el código nativo de Android a través de puentes registrados en la actividad principal: '
    'AniaBridge, HoraAnia, AniaExporta y, desde la 7.32, AniaMedia, que lee la biblioteca de '
    'MediaStore y entrega los resultados en JSON listo para reproducir. Los datos personales '
    '(inventario, notas, memoria, preferencias) se guardan en el propio teléfono, en el '
    'almacenamiento interno de la aplicación, así que ni una copia ni una actualización borra '
    'lo que ya sabía.'))
story.extend(tabla(
    [0.24, 0.42, 0.34],
    ['Capa', 'Qué hace', 'Ejemplos'],
    [
        ['Interfaz web local', 'Todo lo que ves y tocas: chat, panel de sentidos, modales de los módulos', 'index.html, ania.js, módulos JS'],
        ['Cerebro conversacional', 'Corpus de 540 intenciones, LLM estadístico, aprendizaje de patrones', 'ania-corpus540.js, ania-llm.js, CEREBRO'],
        ['Puentes nativos', 'MediaStore, galería, hora, exportación: lo que el web no puede tocar solo', 'AniaMedia (nuevo), AniaBridge, AniaExporta'],
        ['Almacenamiento local', 'Inventario, notas, memoria viva, ajustes de cada módulo', 'localStorage del WebView'],
        ['Nube opcional', 'Cada 4 h en wifi, baja y sube conocimiento nuevo sin borrar nada', 'ania-nube.js + repositorio GitHub'],
    ],
    'Tabla 1. Las cuatro capas de Ania y cómo se reparten el trabajo.'))

# ═══════════════ 2 · Los módulos que ya tenía ═══════════════
story.append(h1('2. Todo lo que Ania ya sabía hacer'))
story.append(cuerpo(
    'Antes de entrar en las novedades conviene tener el mapa completo, porque la fuerza de Ania '
    'está en la suma. El dock lateral reúne los módulos en secciones: tu vida, tu entretenimiento '
    'y tu seguridad. Cada uno guarda sus datos en el teléfono y los pone a disposición de la '
    'conversación: si le preguntas por un evento de la agenda o por un gasto, el cerebro consulta '
    'el módulo antes de responder.'))
story.extend(tabla(
    [0.22, 0.78],
    ['Módulo', 'Qué hace por ti'],
    [
        ['Agenda', 'Recordatorios con fecha y hora, listado de pendientes y avisos hablados en el momento'],
        ['Metas y deseos', 'Sigue tus proyectos con pasos, plazos y motivación; intenciones v3 del núcleo'],
        ['Memoria viva', 'Archivo permanente de la conversación en IndexedDB: nada de lo importante se pierde'],
        ['Alarmas y temporizadores', 'Sonidos, título parpadeante en segundo plano y frases habladas'],
        ['Juegos', 'Mugen Dungeon Kalm, SlimeBubbles y ZombieKalm integrados como modales propios'],
        ['Documentos y estudio', 'PDFs de cursos (Sistemas Operativos, Python) que Ania puede citar y explicar'],
        ['Diccionario y enciclopedia', 'Consultas de definiciones y conceptos sin salir del chat'],
        ['Sentidos en vivo', 'Cámara (visión con gestos y objetos), oído continuo y voz natural para responder'],
        ['Transcripción', 'Convierte a texto lo que se habla alrededor, útil para notas de reuniones'],
        ['Nube neural', 'Sincroniza conocimiento nuevo con tu repositorio cuando hay wifi'],
        ['Seguridad y Guardián', 'Anti-intruso con foto al fallar el patrón y escucha discreta (aplicación aparte)'],
    ],
    'Tabla 2. Los módulos heredados de las versiones anteriores.'))

# ═══════════════ 3 · Inventario ═══════════════
story.append(CondPageBreak(ALTO_UTIL * 0.25))
story.append(h1('3. Inventario: el kardex de tu negocio'))
story.append(cuerpo(
    'El módulo de Inventario (7.31) es un sistema de control de existencias profesional en miniatura, '
    'diseñado tras estudiar cómo funcionan los gestores serios. Su corazón es el kardex: cada compra '
    'y cada venta queda registrada como un movimiento con fecha, cantidad, unidad, importe, precio '
    'por unidad y el stock que queda justo después de ese movimiento. Nunca se borra historia: '
    'si te equivocas, anulas el movimiento y el sistema agrega uno compensatorio, de modo que la '
    'traza queda completa para auditar.'))
story.extend(callout([
    ('4 unidades', 'unidades, libra, kilogramo, litro'),
    ('Promedio', 'método de costeo ponderado del inventario'),
    ('Trazas inmutables', 'anular nunca borra, compensa'),
    ('Alertas de mínimo', 'aviso por producto configurable'),
]))
story.append(h2('3.1. Compras: el precio por unidad se calcula solo'))
story.append(cuerpo(
    'En la pestaña Compras escribes el nombre del producto (con autocompletado de los que ya '
    'existen), escoges su unidad entre unidades, libra, kilogramo o litro, pones la cantidad y el '
    'importe total pagado. Debajo del formulario, en vivo, Ania muestra el precio por unidad: '
    'importe dividido entre cantidad. Si compras 5 unidades de medias por 300, verás $60 por '
    'unidad antes de guardar. Si el producto ya existía con otra unidad, te avisa y no mezcla: '
    'un mismo producto no puede estar en libras y en unidades a la vez, porque eso rompería el '
    'stock.'))
story.append(h2('3.2. Ventas: el rebajo automático'))
story.append(cuerpo(
    'En Ventas escoges el producto de una lista que muestra lo que queda de cada uno, pones la '
    'cantidad vendida y, si quieres, el importe cobrado. Al registrar, el stock baja solo y la '
    'venta queda en las trazas con su fecha, importe y stock resultante. Si pides vender más de '
    'lo que hay, Ania se niega con el mensaje exacto de cuánto queda: no se puede rebajar '
    'stock negativo.'))
story.append(h2('3.3. Resumen, ganancia y alertas'))
story.append(cuerpo(
    'El Resumen muestra el valor total del inventario (stock por costo promedio de cada producto), '
    'el dinero invertido, el cobrado y la ganancia estimada con costeo por promedio ponderado, el '
    'método recomendado para pequeños comercios. Cuando el stock de un producto cae a su nivel '
    'mínimo configurado, aparece en las alertas de la cabecera. El costo promedio no se contamina '
    'con las anulaciones: las compensaciones entran al kardex como devoluciones y devuelven también '
    'el costo de ventas, de modo que la ganancia siempre cuadra.'))
story.append(h2('3.4. El chat también lleva el inventario'))
story.append(cuerpo(
    'Puedes llevar el negocio sin abrir el módulo: dile "compré 3 kilos de arroz por 450" y lo '
    'registra con su precio por kilo; dile "vendí 5 unidades de medias" y rebaja el stock al '
    'instante; pregúntale "cuántas medias quedan", "cuánto he gastado", "qué vendí" o "qué sabes '
    'del arroz" y te responde con los datos reales del kardex. Repetir una venta igual dos veces '
    'seguidas funciona, porque los comandos de inventario pasan antes del filtro anti-repetición '
    'del chat.'))
story.extend(tabla(
    [0.42, 0.58],
    ['Le dices...', 'Ania hace'],
    [
        ['compré 3 kilos de arroz por 450', 'Registra la compra y calcula $150 por kilo'],
        ['vendí 2 unidades de medias por 200', 'Rebaja el stock y deja la venta en las trazas'],
        ['cuántas medias quedan', 'Stock, costo promedio, valor y últimos movimientos'],
        ['cuánto he gastado y cobrado', 'Resumen de dinero con ganancia estimada'],
        ['qué vendí', 'Las últimas ventas con fecha e importe'],
        ['inventario', 'Panorama completo con alertas de stock bajo'],
    ],
    'Tabla 3. Comandos de negocio que entiende por teclado o por voz.'))

# ═══════════════ 4 · Música ═══════════════
story.append(CondPageBreak(ALTO_UTIL * 0.25))
story.append(h1('4. Música: tu reproductor tipo AIMP'))
story.append(cuerpo(
    'El reproductor de música se diseñó estudiando AIMP para Android, un clásico centrado en las '
    'listas de reproducción. Al abrirlo, Ania lee automáticamente toda la música del teléfono a '
    'través del puente AniaMedia (MediaStore) y la organiza por título, artista y álbum. La pestaña '
    'Biblioteca busca mientras escribes dentro de la lista, como el buscador de AIMP; la pestaña '
    'Cola es la lista que está sonando y permite añadir canciones justo detrás de la que suena con '
    'un toque en "+ cola".'))
story.append(h2('4.1. Controles y consola'))
story.append(cuerpo(
    'La consola fija al pie tiene los clásicos: anterior, pausa, play, siguiente, aleatorio y '
    'repetir (toda la lista o una sola pista), más un deslizador de volumen. Al reproducir, Ania '
    'publica los metadatos al sistema Android (MediaSession), así que los controles de la pantalla '
    'de bloqueo y de los auriculares pausan, avanzan y retroceden igual que en cualquier '
    'reproductor profesional.'))
story.append(h2('4.2. Ecualizador, velocidad y apagón'))
story.append(cuerpo(
    'La pestaña EQ trae cinco presets reales de ecualizador de tres bandas (graves, medios y '
    'agudos): plano, bajo, vocal, rock y treble, procesados en vivo con WebAudio. La velocidad de '
    'reproducción se cambia a 0,75, 1, 1,25, 1,5 o 2 veces, y el temporizador de sueño apaga la '
    'música sola a los 15, 30 o 60 minutos, pensado para quedarte dormido oyendo tus temas.'))
story.append(h2('4.3. Le hablas y obedece'))
story.append(cuerpo(
    'Por voz o por teclado: "pon música" arranca con lo último que sonaba, "pon piano ania" busca '
    'la pista que coincida, "siguiente", "anterior", "pausa" y "sigue" son órdenes directas, "sube '
    'el volumen" y "baja el volumen" ajustan por pasos, "temporizador de música 30 min" programa '
    'el apagón y "qué estás reproduciendo" te dice la pista, el lugar en la cola y el minuto exacto.'))

# ═══════════════ 5 · Vídeos ═══════════════
story.append(CondPageBreak(ALTO_UTIL * 0.25))
story.append(h1('5. Vídeos: tu reproductor tipo MX Player'))
story.append(cuerpo(
    'Para los vídeos se estudió MX Player y se copiaron sus dos virtudes principales: descubre '
    'solo todas las carpetas del teléfono que contienen vídeos y hace que manejar la reproducción '
    'con gestos sea instantáneo. Al abrir el módulo ves las carpetas con su número de vídeos y su '
    'peso total; al entrar, cada vídeo muestra su duración y, si lo dejaste a medias, la marca '
    '"quedaste en" con el minuto exacto.'))
story.append(h2('5.1. Gestos como en MX'))
story.extend(tabla(
    [0.38, 0.62],
    ['Gesto', 'Acción'],
    [
        ['Doble toque a la izquierda', 'Retrocede 10 segundos'],
        ['Doble toque a la derecha', 'Avanza 10 segundos'],
        ['Barrido horizontal', 'Buscar en el vídeo (adelante o atrás)'],
        ['Vertical sobre la mitad izquierda', 'Sube o baja el brillo de la pantalla'],
        ['Vertical sobre la mitad derecha', 'Sube o baja el volumen'],
        ['Deslizar hacia abajo', 'Cierra el reproductor'],
    ],
    'Tabla 4. Los gestos del reproductor, idénticos a los de MX Player.'))
story.append(cuerpo(
    'La consola del reproductor tiene barra de progreso con tiempos, modo pantalla completa '
    'estirada o ajustada (el zoom de MX), velocidad de reproducción cíclica (1x, 1,25x, 1,5x, 2x '
    'y 0,75x) y bloqueo táctil: al activarlo la interfaz desaparece y solo queda el candado, para '
    'que un niño o un bolsillo no pausen la película. Cada vídeo guarda su posición cada pocos '
    'segundos; al volver a abrirlo, Ania lo reanuda donde lo dejaste. Y por chat funciona igual: '
    '"pon el video tutorial" abre directamente lo que coincida con ese nombre.'))

# ═══════════════ 6 · Notas ═══════════════
story.append(CondPageBreak(ALTO_UTIL * 0.25))
story.append(h1('6. Notas: muchas notas, y Ania las aprende'))
story.append(cuerpo(
    'El gestor de notas tomó lo mejor de las apps clásicas de notas de tareas: puedes crear todas '
    'las notas que quieras, cada una con título, cuerpo, color propio y una categoría opcional '
    '(casa, estudio, ideas...). Las notas fijadas suben al principio de la cuadrícula, la búsqueda '
    'filtra mientras escribes sobre todos los textos, y el botón de exportar baja todas tus notas '
    'como un archivo de texto listo para respaldar. El editor, con sus seis colores, guarda '
    'al instante y la vista de cuadrícula te deja ver de un vistazo lo que hay.'))
story.append(h2('6.1. Ania aprende lo que escribes'))
story.append(cuerpo(
    'La diferencia con cualquier otra app de notas es que aquí el contenido se queda dentro de la '
    'mente de Ania. Cada nota que guardas se registra también como saber del cerebro conversacional. '
    'Si le preguntas fuera del módulo: "mis notas" te las enumera con sus categorías, "qué dice la '
    'nota compras" te lee la tarjeta completa con el cuerpo, "busca en mis notas arroz" te lista '
    'las coincidencias, "nota: llamar al médico mañana" crea la nota al vuelo sin abrir nada, y '
    '"borra la nota compras" la elimina tras encontrarla por nombre.'))
story.extend(tabla(
    [0.42, 0.58],
    ['Comando', 'Resultado'],
    [
        ['nota: comprar arroz 2kg en la categoría casa', 'Crea la nota con categoría "casa" y color nuevo'],
        ['mis notas', 'Lista con fijadas, categorías y extractos'],
        ['que dice la nota [nombre]', 'Lee el contenido completo de la nota'],
        ['busca en mis notas [texto]', 'Coincidencias por título, cuerpo y categoría'],
        ['borra la nota [nombre]', 'La busca por nombre y la elimina'],
    ],
    'Tabla 5. Las notas en la conversación, sin abrir el módulo.'))

# ═══════════════ 7 · Comandos completos ═══════════════
story.append(CondPageBreak(ALTO_UTIL * 0.25))
story.append(h1('7. Hablar con Ania: el mapa completo de comandos'))
story.append(cuerpo(
    'Todo lo que entra por el chat pasa primero por los módulos con datos propios (inventario, '
    'notas, música y vídeo) y después por el resto del cerebro. Por eso las órdenes de negocio y '
    'de medios no se pierden entre la charla, y por eso el reconocimiento de voz funciona igual '
    'que el teclado: lo que el oído escucha entra por el mismo conducto. Esta es la referencia '
    'completa de frases que Ania entiende al primer intento.'))
story.extend(tabla(
    [0.30, 0.70],
    ['Área', 'Frases que entiende'],
    [
        ['Negocio', 'compré..., vendí..., cuántas X quedan, cuánto he gastado/cobrado/ganado, qué vendí, inventario, kardex, qué sabes de X'],
        ['Música', 'pon música, pon [canción/artista], siguiente, anterior, pausa, sigue, sube/baja el volumen, temporizador de música N min, qué estás reproduciendo, cuánta música tengo'],
        ['Vídeo', 'pon el video [nombre], vídeos, qué vídeos tengo, para el vídeo'],
        ['Notas', 'nota: ..., mis notas, qué dice la nota X, busca en mis notas X, borra la nota X'],
        ['Vida diaria', 'recuérdame X mañana a las 3, metas, deseos, alarmas, temporizador de N minutos'],
        ['Conversación', 'preguntas abiertas, cálculos, enciclopedia, diccionario, documentos de curso, charla libre con el corpus 540'],
    ],
    'Tabla 6. El mapa completo de órdenes y preguntas.'))
story.append(cuerpo(
    'Un detalle de diseño importante: el filtro anti-repetición del chat (que responde con humor '
    'cuando repites la misma frase) se aplica DESPUÉS de los módulos con datos. Así puedes vender '
    'dos veces seguidas la misma cantidad del mismo producto, o pedir dos notas iguales, sin que '
    'Ania te responda con una broma en lugar de ejecutar la orden.'))

# ═══════════════ 8 · Guardián ═══════════════
story.append(h1('8. Ania Guardián v1.3: el centinela corregido'))
story.append(cuerpo(
    'Ania Guardián es la aplicación hermana que protege el teléfono. La versión 1.1 tenía un '
    'defecto serio: un "escudo" que atrapaba las excepciones del hilo de la interfaz y dejaba la '
    'aplicación abierta pero congelada, en pantalla negra. En la 1.2 el escudo se rediseñó: los '
    'errores del hilo de interfaz se devuelven al sistema (aviso visible y reinicio automático) y '
    'una pantalla de emergencia blanca muestra el error si algo falla al dibujar; en la 1.3 se '
    'cortó de raíz la causa real, siete botones que se añadían dos veces al layout y provocaban '
    'un IllegalStateException desde el primer arranque.'))
story.append(cuerpo(
    'La prueba es tan importante como la corrección: la interfaz completa se ejecutó de verdad en '
    'una máquina virtual Java contra un andamiaje de Android que aplica la misma regla del padre '
    'único que el sistema real. Los ocho bloques de prueba pasaron: construcción de la interfaz '
    'sin excepciones, diagnóstico completo, flujo de foto (cámara frontal, captura y guardado en '
    'galería), grabación y guardado de audio, grabación y guardado de vídeo, lista de capturas, '
    'activación del administrador y encendido y apagado de la escucha. El botón DIAGNÓSTICO dentro '
    'de la aplicación te deja repetir esa comprobación en tu propio móvil y ver el resultado en '
    'pantalla.'))
story.extend(tabla(
    [0.30, 0.70],
    ['Función', 'Cómo funciona'],
    [
        ['Foto de prueba', 'Cámara frontal por camera2 con vigía de 15 s; guarda en Pictures/AniaGuardian'],
        ['Grabar audio', 'MediaRecorder con reintento por ajustes mínimos; guarda en Music/AniaGuardian'],
        ['Grabar video', 'Cámara 1 + MediaRecorder con reintento sin audio; guarda en Movies/AniaGuardian'],
        ['Anti-intruso', 'Administrador del dispositivo cuenta patrones fallidos y dispara foto frontal'],
        ['Escucha 24/7', 'Servicio en primer plano tipo micrófono, segmentos de 5 min en la galería'],
        ['Tras reiniciar', 'El receptor de arranque repone la escucha si estaba encendida'],
    ],
    'Tabla 7. Las funciones de Guardián y cómo quedaron tras la corrección.'))

# ═══════════════ 9 · Construcción y pruebas ═══════════════
story.append(h1('9. Cómo se construyó y cómo se probó'))
story.append(cuerpo(
    'La v7.32 se construyó con el mismo flujo industrial de las versiones anteriores, con tres '
    'frentes. Primero el código nativo: una clase puente nueva (AniaMediaBridge) se compiló contra '
    'el framework de Android 14, se convirtió a dex, se desensambló al árbol del proyecto y se '
    'volvió a ensamblar el classes.dex completo, registrando el puente en la actividad principal. '
    'Segundo la web: cuatro módulos JavaScript nuevos (música, vídeo, notas y el conector de '
    'conversación) con su entrada en el dock, sus modales y su gancho al inicio del pipeline del '
    'chat. Tercero el empaquetado: manifiesto binario parcheado a versionCode 42, zip '
    'reconstruido con resources.arsc alineado y firma v1+v2 con el certificado de la suite.'))
story.append(h2('9.1. La prueba antes de la entrega'))
story.append(cuerpo(
    'Los tres módulos se probaron de verdad, ejecutando la interfaz exacta que lleva la APK en un '
    'navegador automatizado con un puente simulado que entrega el mismo JSON que el puente nativo. '
    'El inventario regresó de la prueba en verde (compra con precio por unidad calculado, venta '
    'con rebajo, anulación, mezcla de unidades rechazada, persistencia). La música pasó tocar, '
    'pausar, avanzar, ecualizador y temporizador. El vídeo pasó carpetas, apertura, avance '
    'simulado, reanudación con posición guardada y cierre limpio. Las notas pasaron creación por '
    'chat y por interfaz, búsqueda y lectura. El chat encadenó los cuatro módulos sin un solo '
    'error. Y, como toda prueba honesta, también encontró tres fallos reales que se corrigieron '
    'antes de firmar: una función de repintado mal llamada en música, la posición de vídeo que no '
    'se guardaba en modo demostración y una orden de vídeo que el módulo de música secuestraba.'))
story.extend(callout([
    ('9 bloques', 'de prueba automatizada, todos en verde'),
    ('3 fallos reales', 'encontrados y corregidos antes de firmar'),
    ('v1+v2', 'firma verificada con el certificado de la suite'),
]))

# ═══════════════ 10 · Instalación y datos ═══════════════
story.append(h1('10. Instalación, actualización y tus datos'))
story.append(cuerpo(
    'La instalación es directa por APKLIS o por el archivo APK firmado: al tener el mismo paquete '
    'y el mismo certificado que las versiones anteriores, se instala encima y conserva todo. Tus '
    'datos viven en el teléfono: el inventario y las notas en el almacenamiento interno de la '
    'aplicación, la memoria viva en IndexedDB y las grabaciones de Guardián en las carpetas '
    'AniaGuardian de la galería. Actualizar no borra nada de eso; desinstalar sí, así que si '
    'alguna vez hay que desinstalar, exporta primero tus notas (botón de exportación) y revisa '
    'las trazas del inventario.'))
story.append(h2('10.1. Historial reciente'))
story.extend(tabla(
    [0.16, 0.20, 0.64],
    ['Versión', 'versionCode', 'Qué trajo'],
    [
        ['7.29', '39', 'Sonido natural y voz mejorada del asistente'],
        ['7.30', '40', 'Alertas y temporizadores rediseñados (alarmas2)'],
        ['7.31', '41', 'Inventario con kardex, chat conectado a los datos, GGUF eliminado (197 a 90 MB)'],
        ['7.32', '42', 'Música tipo AIMP, vídeo tipo MX Player, notas con aprendizaje y puente AniaMedia'],
    ],
    'Tabla 8. Las últimas cuatro versiones de la suite.'))
story.append(cuerpo(
    'El código fuente completo de la suite (Guardián v1.3 reconstruible, fuentes de la v7.28 y '
    'todos los scripts de construcción de las versiones nuevas) viaja en el paquete '
    'Ania-TodasLasAPKs-codigo.zip, con leemes de reconstrucción paso a paso. Con eso, Ania no es '
    'solo una aplicación que funciona: es un proyecto que puedes mantener, corregir y hacer crecer '
    'siempre que quieras.'))

doc.multiBuild(story)
print('✓ cuerpo generado:', SALIDA, os.path.getsize(SALIDA), 'bytes')
