# skills/skill_reporte_economico.py
# Genera informes de ingresos/gastos a partir de datos ingresados manualmente

from .skill_utils import guardar_json, cargar_json, formatear_moneda, fecha_actual

def reporte_economico(mensaje: str) -> str:
    """
    Comandos:
    - "registrar ingreso 15000 concepto venta"
    - "registrar gasto 5000 concepto luz"
    - "reporte semanal"
    - "balance"
    """
    mensaje = mensaje.lower()
    if "registrar" in mensaje:
        tipo = None
        if "ingreso" in mensaje:
            tipo = "ingreso"
        elif "gasto" in mensaje:
            tipo = "gasto"
        else:
            return "Especifica 'ingreso' o 'gasto'"
        # extraer monto
        import re
        monto_match = re.search(r'\d+', mensaje)
        if not monto_match:
            return "No se encontró el monto."
        monto = float(monto_match.group(0))
        # extraer concepto después de "concepto"
        concepto = ""
        if "concepto" in mensaje:
            concepto = mensaje.split("concepto")[-1].strip()
        if not concepto:
            concepto = "Sin concepto"
        registro = {
            "tipo": tipo,
            "monto": monto,
            "concepto": concepto,
            "fecha": fecha_actual()
        }
        datos = cargar_json("economico", default={"ingresos": [], "gastos": []})
        if tipo == "ingreso":
            datos["ingresos"].append(registro)
        else:
            datos["gastos"].append(registro)
        guardar_json("economico", datos)
        return f"✅ {tipo.capitalize()} registrado: {formatear_moneda(monto)} por {concepto}"
    
    elif "reporte" in mensaje or "balance" in mensaje:
        datos = cargar_json("economico", default={"ingresos": [], "gastos": []})
        total_ingresos = sum(i["monto"] for i in datos["ingresos"])
        total_gastos = sum(g["monto"] for g in datos["gastos"])
        balance = total_ingresos - total_gastos
        respuesta = f"""
📈 **REPORTE ECONÓMICO TOTAL**
Ingresos: {formatear_moneda(total_ingresos)}
Gastos: {formatear_moneda(total_gastos)}
**Balance: {formatear_moneda(balance)}**
"""
        # últimos 5 movimientos
        movimientos = datos["ingresos"][-3:] + datos["gastos"][-3:]
        movimientos.sort(key=lambda x: x["fecha"], reverse=True)
        if movimientos:
            respuesta += "\nÚltimos movimientos:\n"
            for m in movimientos[:5]:
                respuesta += f"- {m['fecha'][:10]} {m['tipo']}: {formatear_moneda(m['monto'])} ({m['concepto']})\n"
        return respuesta
    
    else:
        return "Comandos: 'registrar ingreso 5000 concepto x', 'registrar gasto 3000 concepto y', 'reporte', 'balance'"

skill_reporte_economico = reporte_economico