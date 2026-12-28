# skills/skill_analisis_logs.py
# Analiza archivos de log en busca de errores, advertencias, etc.

from pathlib import Path

LOGS_FOLDER = Path("./logs")

def analizar_logs(mensaje: str) -> str:
    """
    Uso: "analiza logs" (busca en ./logs todos los .log)
    "muestra errores de app.log"
    "logs resumen"
    """
    if not LOGS_FOLDER.exists():
        LOGS_FOLDER.mkdir()
        return "La carpeta 'logs/' está vacía. Crea archivos .log para analizar."
    
    archivos = list(LOGS_FOLDER.glob("*.log"))
    if not archivos:
        return "No hay archivos .log en la carpeta logs/"
    
    if "resumen" in mensaje or "analiza" in mensaje and "logs" in mensaje:
        resumen = ""
        for archivo in archivos:
            try:
                texto = archivo.read_text(encoding='utf-8', errors='ignore')
                lineas = texto.splitlines()
                errores = [l for l in lineas if "error" in l.lower()]
                warnings = [l for l in lineas if "warn" in l.lower()]
                resumen += f"📄 {archivo.name}: {len(lineas)} líneas, {len(errores)} errores, {len(warnings)} advertencias\n"
            except:
                resumen += f"⚠️ No se pudo leer {archivo.name}\n"
        return resumen if resumen else "No se pudo analizar ningún log."
    
    if "muestra" in mensaje:
        # extraer nombre de archivo
        nombre = mensaje.split("muestra")[-1].strip()
        archivo = LOGS_FOLDER / nombre
        if not archivo.exists():
            return f"No existe el archivo {nombre}"
        texto = archivo.read_text(encoding='utf-8', errors='ignore')
        # filtrar por error o warning si se pide
        if "error" in mensaje.lower():
            lineas = [l for l in texto.splitlines() if "error" in l.lower()]
            resultado = "\n".join(lineas[-20:])  # últimos 20 errores
            return f"🔴 Últimos errores en {nombre}:\n{resultado if resultado else 'No hay errores'}"
        elif "warn" in mensaje.lower():
            lineas = [l for l in texto.splitlines() if "warn" in l.lower()]
            resultado = "\n".join(lineas[-20:])
            return f"⚠️ Últimas advertencias en {nombre}:\n{resultado if resultado else 'No hay warnings'}"
        else:
            # mostrar últimas 30 líneas
            lineas = texto.splitlines()[-30:]
            return f"📜 Últimas 30 líneas de {nombre}:\n" + "\n".join(lineas)
    
    return "Comandos: 'analiza logs' (resumen), 'muestra errores de archivo.log', 'muestra warnings de archivo.log'"

skill_analisis_logs = analizar_logs