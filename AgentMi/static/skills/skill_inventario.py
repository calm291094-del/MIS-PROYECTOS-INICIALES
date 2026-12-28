# skills/skill_inventario.py
# Gestión simple de inventario (productos, cantidades)

from .skill_utils import guardar_json, cargar_json, formatear_moneda

def gestion_inventario(mensaje: str) -> str:
    """
    Comandos:
    - "inventario agregar producto tornillos cantidad 100"
    - "inventario quitar producto cemento cantidad 10"
    - "inventario listar"
    - "inventario ver producto pintura"
    """
    partes = mensaje.lower().split()
    if not partes:
        return "Uso: inventario [agregar|quitar|listar|ver] producto ..."
    
    accion = partes[0] if partes[0] in ["agregar", "quitar", "listar", "ver"] else None
    if not accion:
        # intentar detectar
        for p in ["agregar", "quitar", "listar", "ver"]:
            if p in partes:
                accion = p
                break
    if not accion:
        return "Comando no reconocido. Usa: agregar, quitar, listar o ver"
    
    inventario = cargar_json("inventario", default={"productos": {}})
    
    if accion == "listar":
        if not inventario["productos"]:
            return "📦 El inventario está vacío."
        respuesta = "📋 **Inventario actual:**\n"
        for prod, data in inventario["productos"].items():
            respuesta += f"- {prod}: {data['cantidad']} unidades (precio: {formatear_moneda(data.get('precio',0))})\n"
        return respuesta
    
    if accion == "ver":
        # extraer nombre producto después de "ver"
        resto = mensaje[3:].strip()
        if not resto:
            return "Indica qué producto ver."
        prod = resto.split()[0]
        if prod in inventario["productos"]:
            data = inventario["productos"][prod]
            return f"📦 {prod}: cantidad {data['cantidad']}, precio {formatear_moneda(data.get('precio',0))}"
        else:
            return f"Producto '{prod}' no existe."
    
    # Para agregar o quitar necesitamos producto y cantidad
    # Buscar "producto" y "cantidad" en el texto
    import re
    producto_match = re.search(r'(?:producto|articulo|item)\s+([a-záéíóúñ\s]+?)(?:\s+cantidad|\s*$)', mensaje.lower())
    cantidad_match = re.search(r'(?:cantidad|cant)\s+(\d+)', mensaje.lower())
    
    if not producto_match:
        return "No especificaste producto. Ejemplo: 'inventario agregar producto martillo cantidad 5'"
    producto = producto_match.group(1).strip()
    cantidad = int(cantidad_match.group(1)) if cantidad_match else 1
    
    if accion == "agregar":
        inventario["productos"][producto] = inventario["productos"].get(producto, {"cantidad": 0, "precio": 0})
        inventario["productos"][producto]["cantidad"] += cantidad
        guardar_json("inventario", inventario)
        return f"✅ Se agregaron {cantidad} unidades de '{producto}'. Nuevo stock: {inventario['productos'][producto]['cantidad']}"
    
    elif accion == "quitar":
        if producto not in inventario["productos"]:
            return f"❌ El producto '{producto}' no existe."
        actual = inventario["productos"][producto]["cantidad"]
        if actual < cantidad:
            return f"⚠️ No hay suficiente stock. Solo {actual} unidades disponibles."
        inventario["productos"][producto]["cantidad"] -= cantidad
        guardar_json("inventario", inventario)
        return f"✅ Se quitaron {cantidad} unidades de '{producto}'. Stock restante: {inventario['productos'][producto]['cantidad']}"

skill_inventario = gestion_inventario