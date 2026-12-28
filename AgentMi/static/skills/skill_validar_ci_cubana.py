# skills/skill_validar_ci_cubana.py
# Valida número de carné de identidad cubano (11 dígitos, algoritmo modular)

import re

def validar_ci_cubana(mensaje: str) -> str:
    """
    Uso: "validar CI 88010112345" o "verificar identidad 92021567890"
    """
    # Buscar un número de 11 dígitos
    match = re.search(r'\b(\d{11})\b', mensaje)
    if not match:
        return "No se encontró un CI de 11 dígitos. Ejemplo: 88010112345"
    ci = match.group(1)
    # Algoritmo de validación cubano (módulo 11)
    coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2, 1]
    suma = 0
    for i in range(10):
        digito = int(ci[i])
        producto = digito * coeficientes[i]
        suma += producto if producto < 10 else (producto - 9)
    digito_verificador = (10 - (suma % 10)) % 10
    valido = (digito_verificador == int(ci[10]))
    
    # Extraer fecha de nacimiento
    año = int(ci[0:2])
    mes = int(ci[2:4])
    dia = int(ci[4:6])
    año_completo = 1900 + año if año >= 60 else 2000 + año  # años 00-59 son 2000, 60-99 1900
    try:
        from datetime import date
        fecha_nac = date(año_completo, mes, dia)
    except:
        fecha_str = "inválida"
    else:
        fecha_str = fecha_nac.strftime("%d/%m/%Y")
    
    if valido:
        return f"✅ CI {ci} es VÁLIDO. Fecha de nacimiento: {fecha_str}. Género: {'Masculino' if int(ci[9]) % 2 == 0 else 'Femenino'} (según penúltimo dígito)."
    else:
        return f"❌ CI {ci} NO es válido (dígito de control incorrecto)."

skill_validar_ci = validar_ci_cubana