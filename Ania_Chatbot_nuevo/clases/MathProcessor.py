# ============================
# CLASE 1: MathProcessor (MEJORADA)
# ============================
import math
import re

class MathProcessor:
    """Procesador matemático mejorado con operaciones extendidas"""
    
    @staticmethod
    def realizar_operacion(operacion, num1, num2=None):
        try:
            num1 = float(num1)
            if num2:
                num2 = float(num2)
            
            if operacion == "suma":
                return str(num1 + num2)
            elif operacion == "resta":
                return str(num1 - num2)
            elif operacion == "multiplicacion":
                return str(num1 * num2)
            elif operacion == "division":
                if num2 == 0:
                    return "ERROR: División por cero"
                return str(num1 / num2)
        except:
            return "ERROR"
    
    @staticmethod
    def calcular_trigonometria(funcion, angulo):
        try:
            radianes = math.radians(float(angulo))
            if funcion == "seno":
                return str(round(math.sin(radianes), 4))
            elif funcion == "coseno":
                return str(round(math.cos(radianes), 4))
            elif funcion == "tangente":
                result = math.tan(radianes)
                if abs(result) > 1e10:  # Evitar valores infinitos
                    return "ERROR: Tangente indefinida"
                return str(round(result, 4))
        except:
            return "ERROR"
    
    @staticmethod
    def decimal_a_binario(numero):
        try:
            return bin(int(numero))[2:]
        except:
            return "ERROR"
    
    @staticmethod
    def binario_a_decimal(binario_str):
        try:
            return str(int(binario_str, 2))
        except:
            return "ERROR"
    
    @staticmethod
    def calcular_raiz(numero):
        try:
            num = float(numero)
            if num < 0:
                return "ERROR: Raíz de número negativo"
            return str(round(math.sqrt(num), 4))
        except:
            return "ERROR"
    
    @staticmethod
    def calcular_potencia(base, exponente):
        try:
            return str(round(math.pow(float(base), float(exponente)), 4))
        except:
            return "ERROR"
    
    @staticmethod
    def procesar_expresion_matematica(texto):
        """Detecta y procesa expresiones matemáticas en el texto"""
        patrones = {
            r'(\d+(?:\.\d+)?)\s*\+\s*(\d+(?:\.\d+)?)': 'suma',
            r'(\d+(?:\.\d+)?)\s*\-\s*(\d+(?:\.\d+)?)': 'resta',
            r'(\d+(?:\.\d+)?)\s*\*\s*(\d+(?:\.\d+)?)': 'multiplicacion',
            r'(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)': 'division',
            r'sen\((\d+(?:\.\d+)?)\)': 'seno',
            r'cos\((\d+(?:\.\d+)?)\)': 'coseno',
            r'tan\((\d+(?:\.\d+)?)\)': 'tangente',
            r'raiz\s+de\s+(\d+(?:\.\d+)?)': 'raiz',
            r'(\d+(?:\.\d+)?)\s*\^\s*(\d+(?:\.\d+)?)': 'potencia',
            r'binario\s+de\s+(\d+)': 'decimal_a_binario',
            r'decimal\s+de\s+([01]+)': 'binario_a_decimal'
        }
        
        for patron, operacion in patrones.items():
            match = re.search(patron, texto.lower())
            if match:
                if operacion in ['suma', 'resta', 'multiplicacion', 'division']:
                    return MathProcessor.realizar_operacion(
                        operacion, match.group(1), match.group(2)
                    )
                elif operacion in ['seno', 'coseno', 'tangente']:
                    return MathProcessor.calcular_trigonometria(
                        operacion, match.group(1)
                    )
                elif operacion == 'raiz':
                    return MathProcessor.calcular_raiz(match.group(1))
                elif operacion == 'potencia':
                    return MathProcessor.calcular_potencia(
                        match.group(1), match.group(2)
                    )
                elif operacion == 'decimal_a_binario':
                    return MathProcessor.decimal_a_binario(match.group(1))
                elif operacion == 'binario_a_decimal':
                    return MathProcessor.binario_a_decimal(match.group(1))
        
        # Intentar evaluar expresión matemática directa
        try:
            # Eliminar letras y espacios, mantener operadores matemáticos
            expr = re.sub(r'[^\d\+\-\*\/\(\)\.\^]', '', texto)
            if expr and len(expr) > 2 and any(op in expr for op in '+-*/^'):
                # Reemplazar ^ por ** para evaluación
                expr = expr.replace('^', '**')
                result = eval(expr)
                return str(round(result, 4))
        except:
            pass
        
        return None