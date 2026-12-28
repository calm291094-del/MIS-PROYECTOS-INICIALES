# skills/skill_tareas.py
# Lista de tareas pendientes (TODO list)

from .skill_utils import guardar_json, cargar_json, fecha_actual

def gestion_tareas(mensaje: str) -> str:
    """
    Comandos:
    - "tarea agregar 'Redactar informe'"
    - "tarea listar"
    - "tarea completar 2" (por número)
    - "tarea eliminar 1"
    """
    mensaje = mensaje.lower()
    tareas = cargar_json("tareas", default=[])
    
    if "agregar" in mensaje:
        # extraer texto entre comillas o después de agregar
        import re
        texto_match = re.search(r'[\'"](.*?)[\'"]', mensaje)
        if not texto_match:
            texto = mensaje.split("agregar")[-1].strip()
            if not texto:
                return "Especifica la tarea. Ejemplo: tarea agregar 'Llamar cliente'"
        else:
            texto = texto_match.group(1)
        tareas.append({"texto": texto, "completada": False, "creada": fecha_actual()})
        guardar_json("tareas", tareas)
        return f"✅ Tarea agregada: {texto}"
    
    elif "listar" in mensaje:
        if not tareas:
            return "No hay tareas pendientes."
        resp = "📋 **Lista de tareas:**\n"
        for i, t in enumerate(tareas, 1):
            estado = "✔️" if t.get("completada") else "⭕"
            resp += f"{i}. {estado} {t['texto']}\n"
        return resp
    
    elif "completar" in mensaje:
        numeros = [int(s) for s in mensaje.split() if s.isdigit()]
        if not numeros:
            return "Indica el número de tarea a completar."
        idx = numeros[0] - 1
        if 0 <= idx < len(tareas):
            tareas[idx]["completada"] = True
            guardar_json("tareas", tareas)
            return f"✅ Tarea '{tareas[idx]['texto']}' marcada como completada."
        else:
            return "Número de tarea inválido."
    
    elif "eliminar" in mensaje:
        numeros = [int(s) for s in mensaje.split() if s.isdigit()]
        if not numeros:
            return "Indica el número de tarea a eliminar."
        idx = numeros[0] - 1
        if 0 <= idx < len(tareas):
            eliminada = tareas.pop(idx)
            guardar_json("tareas", tareas)
            return f"🗑️ Tarea '{eliminada['texto']}' eliminada."
        else:
            return "Número inválido."
    
    return "Comandos: tarea agregar '...', tarea listar, tarea completar número, tarea eliminar número"

skill_tareas = gestion_tareas