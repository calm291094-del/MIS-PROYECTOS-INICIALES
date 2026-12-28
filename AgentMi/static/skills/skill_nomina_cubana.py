# skills/skill_nomina_cubana.py
# Cálculo de nómina según tasas cubanas (seguridad social, impuestos)
# Basado en normativas simuladas (ajustables)

import re
from .skill_utils import guardar_json, cargar_json, formatear_moneda

# Parámetros fiscales estimados para Cuba (2025-2026)
# Estos valores pueden ajustarse por el usuario editando este archivo
TASA_SS = 0.09      # 9% contribución a la seguridad social (trabajador)
TASA_SS_PATRONAL = 0.14  # 14% aporte patronal (no se descuenta al empleado)
TASA_IMPUESTO = 0.05  # 5% impuesto sobre utilidades (simplificado)

def calcular_nomina(mensaje: str) -> str:
    """
    Uso: "calcula nómina para 5 empleados con salario 6000 CUP cada uno"
    o "nomina empleado Juan salario 8000"
    """
    mensaje = mensaje.lower()
    # Extraer números: salario base, cantidad de empleados
    numeros = re.findall(r'\d+', mensaje)
    salario_mensual = None
    cantidad = 1
    
    # Buscar patrón "salario X CUP" o similar
    for i, token in enumerate(mensaje.split()):
        if token == "salario" and i+1 < len(mensaje.split()):
            try:
                salario_mensual = int(mensaje.split()[i+1])
                break
            except:
                pass
    
    if not salario_mensual and numeros:
        salario_mensual = int(numeros[0])
        if len(numeros) > 1:
            cantidad = int(numeros[1])
    else:
        return "❌ No entendí el salario. Ejemplo: 'calcula nómina salario 7000 CUP para 3 empleados'"
    
    if salario_mensual < 2100:
        return "⚠️ El salario mínimo en Cuba es 2100 CUP (aprox). Revisa la cifra."
    
    # Cálculos
    ss_trabajador = salario_mensual * TASA_SS
    salario_neto = salario_mensual - ss_trabajador
    impuesto = salario_neto * TASA_IMPUESTO  # simplificado
    salario_final = salario_neto - impuesto
    
    costo_patronal = salario_mensual + (salario_mensual * TASA_SS_PATRONAL)
    total_nomina = costo_patronal * cantidad
    
    respuesta = f"""
📊 **NÓMINA (valores estimados - referencial)**
Salario bruto: {formatear_moneda(salario_mensual)}
- Seguridad Social (9%): -{formatear_moneda(ss_trabajador)}
= Salario neto: {formatear_moneda(salario_neto)}
- Impuesto (5% sobre neto): -{formatear_moneda(impuesto)}
**Salario a pagar al empleado: {formatear_moneda(salario_final)}**

Costo total empleado para la empresa: {formatear_moneda(costo_patronal)}
Para {cantidad} empleado(s): **Total nómina = {formatear_moneda(total_nomina)}**
"""
    # Guardar un registro
    datos = cargar_json("registro_nominas", default={"nominas": []})
    datos["nominas"].append({
        "fecha": __import__("datetime").datetime.now().isoformat(),
        "empleados": cantidad,
        "salario_bruto": salario_mensual,
        "total": total_nomina
    })
    guardar_json("registro_nominas", datos)
    
    return respuesta

# Nombre de la skill que el CEO detectará
skill_nomina = calcular_nomina