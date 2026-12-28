# skills/skill_contactos.py
# Agenda de contactos simple

from .skill_utils import guardar_json, cargar_json

def contactos(mensaje: str) -> str:
    """
    Comandos:
    - "contacto agregar nombre Juan teléfono 55555555 email juan@mail.com"
    - "contacto buscar Juan"
    - "contacto listar"
    - "contacto eliminar Juan"
    """
    mensaje = mensaje.lower()
    if "agregar" in mensaje:
        import re
        nombre_match = re.search(r'nombre\s+([a-záéíóúñ\s]+?)(?:\s+teléfono|\s+telefono|$)', mensaje)
        telefono_match = re.search(r'tel(?:éfono|efono)?\s+(\d+)', mensaje)
        email_match = re.search(r'email\s+([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,})', mensaje)
        if not nombre_match:
            return "Especifica 'nombre ...'"
        nombre = nombre_match.group(1).strip()
        telefono = telefono_match.group(1) if telefono_match else ""
        email = email_match.group(1) if email_match else ""
        contactos = cargar_json("contactos", default={})
        contactos[nombre] = {"telefono": telefono, "email": email}
        guardar_json("contactos", contactos)
        return f"✅ Contacto {nombre} agregado."
    
    elif "listar" in mensaje:
        contactos = cargar_json("contactos", default={})
        if not contactos:
            return "No hay contactos."
        resp = "📇 Lista de contactos:\n"
        for nom, datos in contactos.items():
            resp += f"- {nom}: tel {datos.get('telefono','-')}, email {datos.get('email','-')}\n"
        return resp
    
    elif "buscar" in mensaje:
        nombre = mensaje.split("buscar")[-1].strip()
        contactos = cargar_json("contactos", default={})
        if nombre in contactos:
            d = contactos[nombre]
            return f"📞 {nombre}: tel {d.get('telefono','-')}, email {d.get('email','-')}"
        else:
            return f"No se encontró '{nombre}'"
    
    elif "eliminar" in mensaje:
        nombre = mensaje.split("eliminar")[-1].strip()
        contactos = cargar_json("contactos", default={})
        if nombre in contactos:
            del contactos[nombre]
            guardar_json("contactos", contactos)
            return f"🗑️ Contacto {nombre} eliminado."
        else:
            return f"No existe {nombre}"
    
    return "Comandos: 'contacto agregar nombre X teléfono Y', 'contacto listar', 'buscar X', 'eliminar X'"

skill_contactos = contactos