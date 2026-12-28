# skills/skill_calculadora_cientifica.py
# Calculadora científica con funciones avanzadas: trigonometría, logaritmos, raíces, estadística, conversiones

import math
import re
from typing import Union, List, Tuple

def calculadora_cientifica(mensaje: str) -> str:
    """
    Comandos:
    - "calc sen 30"
    - "calc cos 45 grados"
    - "calc raiz cuadrada de 144"
    - "calc log 100"
    - "calc ln 10"
    - "calc potencia 2 8" (2^8)
    - "calc factorial 5"
    - "calc estadistica 5,8,12,15,20"
    - "calc promedio 10 20 30"
    - "calc ecuacion cuadratica 1 -5 6"
    - "calc senh 1" (seno hiperbólico)
    - "calc arctan 1"
    - "calc pi" / "calc e"
    - "calc conversion 180 grados radianes"
    - "calc ayuda"
    """
    mensaje = mensaje.lower().strip()
    
    # Quitar prefijo "calc"
    if mensaje.startswith("calc "):
        mensaje = mensaje[5:]
    elif mensaje.startswith("calculadora "):
        mensaje = mensaje[11:]
    
    # === AYUDA ===
    if mensaje in ["ayuda", "help", "comandos"]:
        return mostrar_ayuda()
    
    # === CONSTANTES ===
    if mensaje == "pi":
        return f"π = {math.pi:.10f}"
    if mensaje == "e":
        return f"e (número de Euler) = {math.e:.10f}"
    
    # === SENO ===
    sen_match = re.search(r'sen\s+(\d+(?:\.\d+)?)\s*(grados|radianes|rad)?', mensaje)
    if sen_match:
        valor = float(sen_match.group(1))
        unidad = sen_match.group(2) if sen_match.group(2) else "radianes"
        if unidad == "grados":
            valor = math.radians(valor)
        resultado = math.sin(valor)
        return f"sen({sen_match.group(1)} {unidad}) = {resultado:.8f}"
    
    # === COSENO ===
    cos_match = re.search(r'cos\s+(\d+(?:\.\d+)?)\s*(grados|radianes|rad)?', mensaje)
    if cos_match:
        valor = float(cos_match.group(1))
        unidad = cos_match.group(2) if cos_match.group(2) else "radianes"
        if unidad == "grados":
            valor = math.radians(valor)
        resultado = math.cos(valor)
        return f"cos({cos_match.group(1)} {unidad}) = {resultado:.8f}"
    
    # === TANGENTE ===
    tan_match = re.search(r'tan\s+(\d+(?:\.\d+)?)\s*(grados|radianes|rad)?', mensaje)
    if tan_match:
        valor = float(tan_match.group(1))
        unidad = tan_match.group(2) if tan_match.group(2) else "radianes"
        if unidad == "grados":
            valor = math.radians(valor)
        resultado = math.tan(valor)
        return f"tan({tan_match.group(1)} {unidad}) = {resultado:.8f}"
    
    # === ARCO SENO (arcoseno) ===
    asin_match = re.search(r'arcosen\s+(\d+(?:\.\d+)?)', mensaje)
    if asin_match:
        valor = float(asin_match.group(1))
        if -1 <= valor <= 1:
            resultado = math.asin(valor)
            return f"arcsen({valor}) = {resultado:.8f} rad = {math.degrees(resultado):.2f}°"
        return f"❌ arcsen requiere valor entre -1 y 1. Recibido: {valor}"
    
    # === ARCO COSENO ===
    acos_match = re.search(r'arcocos\s+(\d+(?:\.\d+)?)', mensaje)
    if acos_match:
        valor = float(acos_match.group(1))
        if -1 <= valor <= 1:
            resultado = math.acos(valor)
            return f"arccos({valor}) = {resultado:.8f} rad = {math.degrees(resultado):.2f}°"
        return f"❌ arccos requiere valor entre -1 y 1"
    
    # === ARCO TANGENTE ===
    atan_match = re.search(r'arctan\s+(\d+(?:\.\d+)?)', mensaje)
    if atan_match:
        valor = float(atan_match.group(1))
        resultado = math.atan(valor)
        return f"arctan({valor}) = {resultado:.8f} rad = {math.degrees(resultado):.2f}°"
    
    # === SENO HIPERBÓLICO ===
    sinh_match = re.search(r'senh\s+(\d+(?:\.\d+)?)', mensaje)
    if sinh_match:
        valor = float(sinh_match.group(1))
        resultado = math.sinh(valor)
        return f"senh({valor}) = {resultado:.8f}"
    
    # === COSENO HIPERBÓLICO ===
    cosh_match = re.search(r'cosh\s+(\d+(?:\.\d+)?)', mensaje)
    if cosh_match:
        valor = float(cosh_match.group(1))
        resultado = math.cosh(valor)
        return f"cosh({valor}) = {resultado:.8f}"
    
    # === RAÍZ CUADRADA ===
    sqrt_match = re.search(r'(?:raiz cuadrada|raíz cuadrada|sqrt)\s+de\s+(\d+(?:\.\d+)?)', mensaje)
    if sqrt_match:
        valor = float(sqrt_match.group(1))
        if valor >= 0:
            resultado = math.sqrt(valor)
            return f"√{valor} = {resultado:.8f}"
        return f"❌ Raíz cuadrada de número negativo: {valor}"
    
    # === RAÍZ N-ÉSIMA ===
    root_match = re.search(r'raiz\s+(\d+)\s+de\s+(\d+(?:\.\d+)?)', mensaje)
    if root_match:
        n = int(root_match.group(1))
        valor = float(root_match.group(2))
        if valor >= 0 or n % 2 == 1:
            resultado = valor ** (1/n)
            return f"∛?{valor} = {resultado:.8f}"
        return f"❌ Raíz par de número negativo"
    
    # === POTENCIA ===
    pow_match = re.search(r'potencia\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)', mensaje)
    if pow_match:
        base = float(pow_match.group(1))
        exp = float(pow_match.group(2))
        resultado = base ** exp
        return f"{base}^{exp} = {resultado:.8f}"
    
    # === EXPONENCIAL ===
    exp_match = re.search(r'exp\s+(\d+(?:\.\d+)?)', mensaje)
    if exp_match:
        valor = float(exp_match.group(1))
        resultado = math.exp(valor)
        return f"e^{valor} = {resultado:.8f}"
    
    # === LOGARITMO BASE 10 ===
    log_match = re.search(r'log\s+(\d+(?:\.\d+)?)', mensaje)
    if log_match:
        valor = float(log_match.group(1))
        if valor > 0:
            resultado = math.log10(valor)
            return f"log₁₀({valor}) = {resultado:.8f}"
        return f"❌ Logaritmo de número no positivo: {valor}"
    
    # === LOGARITMO NATURAL (LN) ===
    ln_match = re.search(r'ln\s+(\d+(?:\.\d+)?)', mensaje)
    if ln_match:
        valor = float(ln_match.group(1))
        if valor > 0:
            resultado = math.log(valor)
            return f"ln({valor}) = {resultado:.8f}"
        return f"❌ Logaritmo natural de número no positivo: {valor}"
    
    # === LOGARITMO BASE PERSONALIZADA ===
    log_base_match = re.search(r'log\s+base\s+(\d+(?:\.\d+)?)\s+de\s+(\d+(?:\.\d+)?)', mensaje)
    if log_base_match:
        base = float(log_base_match.group(1))
        valor = float(log_base_match.group(2))
        if base > 0 and base != 1 and valor > 0:
            resultado = math.log(valor, base)
            return f"log_{base}({valor}) = {resultado:.8f}"
        return f"❌ Base debe ser >0 y ≠1, valor >0"
    
    # === FACTORIAL ===
    fact_match = re.search(r'factorial\s+(\d+)', mensaje)
    if fact_match:
        n = int(fact_match.group(1))
        if n >= 0 and n <= 170:  # límite práctico
            resultado = math.factorial(n)
            return f"{n}! = {resultado}"
        return f"❌ Factorial de {n} no soportado (debe ser 0-170)"
    
    # === ESTADÍSTICA (media, mediana, moda, desviación) ===
    stat_match = re.search(r'estadistica\s+([\d,\s]+)', mensaje)
    if stat_match:
        numeros_str = stat_match.group(1)
        numeros = [float(x.strip()) for x in re.findall(r'\d+(?:\.\d+)?', numeros_str)]
        if len(numeros) < 2:
            return "❌ Necesito al menos 2 números para estadística"
        
        media = sum(numeros) / len(numeros)
        numeros_ordenados = sorted(numeros)
        mediana = numeros_ordenados[len(numeros_ordenados)//2] if len(numeros_ordenados) % 2 else (numeros_ordenados[len(numeros_ordenados)//2 - 1] + numeros_ordenados[len(numeros_ordenados)//2]) / 2
        varianza = sum((x - media) ** 2 for x in numeros) / len(numeros)
        desviacion = math.sqrt(varianza)
        
        return f"""
📊 **Estadística de {len(numeros)} valores**
Media (promedio): {media:.4f}
Mediana: {mediana:.4f}
Varianza: {varianza:.4f}
Desviación estándar: {desviacion:.4f}
Mínimo: {min(numeros):.4f}
Máximo: {max(numeros):.4f}
"""
    
    # === PROMEDIO simple ===
    avg_match = re.search(r'promedio\s+([\d,\s]+)', mensaje)
    if avg_match:
        numeros = [float(x.strip()) for x in re.findall(r'\d+(?:\.\d+)?', avg_match.group(1))]
        if numeros:
            resultado = sum(numeros) / len(numeros)
            return f"Promedio de {numeros} = {resultado:.4f}"
    
    # === ECUACIÓN CUADRÁTICA ===
    cuad_match = re.search(r'ecuacion cuadratica\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)', mensaje)
    if cuad_match:
        a = float(cuad_match.group(1))
        b = float(cuad_match.group(2))
        c = float(cuad_match.group(3))
        if a == 0:
            return "❌ Coeficiente 'a' no puede ser 0 (no es cuadrática)"
        
        discriminante = b**2 - 4*a*c
        if discriminante > 0:
            x1 = (-b + math.sqrt(discriminante)) / (2*a)
            x2 = (-b - math.sqrt(discriminante)) / (2*a)
            return f"Ecuación: {a}x² + {b}x + {c} = 0\nx₁ = {x1:.6f}\nx₂ = {x2:.6f}"
        elif discriminante == 0:
            x = -b / (2*a)
            return f"Ecuación: {a}x² + {b}x + {c} = 0\nx = {x:.6f} (doble)"
        else:
            real = -b / (2*a)
            imag = math.sqrt(abs(discriminante)) / (2*a)
            return f"Ecuación: {a}x² + {b}x + {c} = 0\nx₁ = {real:.6f} + {imag:.6f}i\nx₂ = {real:.6f} - {imag:.6f}i"
    
    # === CONVERSIÓN grados <-> radianes ===
    conv_match = re.search(r'conversion\s+(\d+(?:\.\d+)?)\s+(grados|radianes|rad)\s+(grados|radianes|rad)', mensaje)
    if conv_match:
        valor = float(conv_match.group(1))
        desde = conv_match.group(2)
        hacia = conv_match.group(3)
        
        if desde == "grados" and hacia in ["radianes", "rad"]:
            resultado = math.radians(valor)
            return f"{valor}° = {resultado:.8f} rad"
        elif desde in ["radianes", "rad"] and hacia == "grados":
            resultado = math.degrees(valor)
            return f"{valor} rad = {resultado:.8f}°"
        else:
            return f"Conversión no soportada. Usa 'grados' y 'radianes'"
    
    # === VALOR ABSOLUTO ===
    abs_match = re.search(r'absoluto\s+([+-]?\d+(?:\.\d+)?)', mensaje)
    if abs_match:
        valor = float(abs_match.group(1))
        return f"|{valor}| = {abs(valor)}"
    
    # === REDONDEO ===
    round_match = re.search(r'redondear\s+(\d+(?:\.\d+)?)\s+a\s+(\d+)', mensaje)
    if round_match:
        valor = float(round_match.group(1))
        decimales = int(round_match.group(2))
        return f"round({valor}, {decimales}) = {round(valor, decimales)}"
    
    # Si no reconoce nada
    return f"❌ Función no reconocida: '{mensaje}'\n\n{mostrar_ayuda()}"

def mostrar_ayuda() -> str:
    return """
🔬 **CALCULADORA CIENTÍFICA - COMANDOS**

**Trigonométricos:**
• `calc sen 30 grados` | `calc cos 45 rad` | `calc tan 60 grados`
• `calc arcsen 0.5` | `calc arctan 1`

**Hiperbólicos:**
• `calc senh 1` | `calc cosh 2`

**Logaritmos:**
• `calc log 100` (base 10) | `calc ln 10` (natural)
• `calc log base 2 de 8`

**Potencia y raíces:**
• `calc potencia 2 8` (2⁸) | `calc raiz cuadrada de 144`
• `calc exp 2` (e²) | `calc factorial 5`

**Estadística:**
• `calc estadistica 5,8,12,15,20` | `calc promedio 10 20 30`

**Álgebra:**
• `calc ecuacion cuadratica 1 -5 6` (x² -5x +6 = 0)

**Conversiones:**
• `calc conversion 180 grados radianes`

**Constantes:**
• `calc pi` | `calc e`

**Otros:**
• `calc absoluto -15` | `calc redondear 3.14159 a 2`
"""

# Exportar skill
skill_calculadora = calculadora_cientifica