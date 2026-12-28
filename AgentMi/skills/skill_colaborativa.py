# skills/skill_colaborativa.py
# Permite a los agentes (y al usuario) compartir conocimientos entre skills

from .skill_utils import guardar_json, cargar_json, fecha_actual

def compartir_conocimiento(mensaje: str) -> str:
    """
    Uso: "aprender que el cliente ABC prefiere factura en formato PDF"
    "recuerda que la clave del wifi es 12345"
    "qué sabes sobre precios?"
    """
    mensaje = mensaje.lower()
    if "aprender" in mensaje or "recuerda" in mensaje:
        # extraer el conocimiento después de "aprender que" o "recuerda que"
        texto = mensaje.split("aprender que")[-1] if "aprender que" in mensaje else mensaje.split("recuerda que")[-1]
        if not texto.strip():
            texto = mensaje
        conocimiento = {"texto": texto.strip(), "fecha": fecha_actual(), "tipo": "aprendido"}
        base = cargar_json("conocimiento_compartido", default={"datos": []})
        base["datos"].append(conocimiento)
        guardar_json("conocimiento_compartido", base)
        return f"🧠 Aprendido: {texto}"
    
    elif "qué sabes" in mensaje or "dime sobre" in mensaje:
        # buscar coincidencias
        query = mensaje.split("sobre")[-1].strip() if "sobre" in mensaje else mensaje
        base = cargar_json("conocimiento_compartido", default={"datos": []})
        coincidencias = []
        for item in base["datos"][-50:]:  # últimos 50
            if query in item["texto"]:
                coincidencias.append(item["texto"])
        if coincidencias:
            return "📚 Según lo aprendido:\n- " + "\n- ".join(coincidencias[-5:])
        else:
            return "No tengo conocimiento compartido sobre eso. Puedes enseñarme con 'aprender que ...'"
    
    return "Comandos: 'aprender que [algo]', 'qué sabes sobre [tema]'"

skill_colaborativa = compartir_conocimiento