# AgentTrabajadores/code_reviewer_agent.py
"""
Agente especializado en revisión de código
Análisis de calidad, seguridad y buenas prácticas
"""

import re
from typing import Dict, List, Any, Tuple


class CodeReviewerAgent:
    """
    Agente que revisa código y proporciona feedback detallado
    """
    
    def __init__(self, name: str = "CodeReviewer"):
        self.name = name
        self.role = "Code Reviewer Senior"
        
        # Reglas de revisión
        self.review_rules = {
            "security": self._check_security,
            "performance": self._check_performance,
            "style": self._check_style,
            "best_practices": self._check_best_practices,
            "documentation": self._check_documentation
        }
    
    async def review_code(self, code: str, language: str = "python", 
                          depth: str = "standard") -> Dict[str, Any]:
        """
        Revisa código y genera reporte detallado
        depth: "quick", "standard", "deep"
        """
        print(f"🔍 {self.name}: Revisando código ({depth} analysis)...")
        
        issues = []
        suggestions = []
        rating = 10  # Puntaje inicial 10/10
        
        # Aplicar todas las reglas de revisión
        for rule_name, rule_func in self.review_rules.items():
            rule_issues, rule_suggestions, rule_score = rule_func(code)
            issues.extend(rule_issues)
            suggestions.extend(rule_suggestions)
            rating -= rule_score
        
        rating = max(0, min(10, rating))
        
        # Determinar calidad
        if rating >= 8:
            quality = "Excelente"
        elif rating >= 6:
            quality = "Bueno"
        elif rating >= 4:
            quality = "Aceptable"
        else:
            quality = "Necesita mejora"
        
        # Generar reporte
        report = self._generate_report(code, issues, suggestions, rating, quality)
        
        return {
            "quality": quality,
            "rating": f"{rating}/10",
            "issues_count": len(issues),
            "suggestions_count": len(suggestions),
            "issues": issues[:10],  # Limitar a 10
            "suggestions": suggestions[:10],
            "report": report
        }
    
    def _check_security(self, code: str) -> Tuple[List, List, int]:
        """Verifica problemas de seguridad"""
        issues = []
        suggestions = []
        score_penalty = 0
        
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # eval() es peligroso
            if 'eval(' in line:
                issues.append({
                    "line": i,
                    "severity": "high",
                    "type": "security",
                    "message": "Uso de eval() - Puede ejecutar código arbitrario"
                })
                suggestions.append("Evitar eval(). Usar alternativas como ast.literal_eval()")
                score_penalty += 1
            
            # exec() es peligroso
            if 'exec(' in line:
                issues.append({
                    "line": i,
                    "severity": "high",
                    "type": "security",
                    "message": "Uso de exec() - Permite ejecución de código dinámico"
                })
                suggestions.append("Evitar exec(). Considerar otras estructuras de datos")
                score_penalty += 1
            
            # __import__ dinámico
            if '__import__(' in line:
                issues.append({
                    "line": i,
                    "severity": "medium",
                    "type": "security",
                    "message": "Importación dinámica - Riesgo de inyección"
                })
                suggestions.append("Usar import estático cuando sea posible")
                score_penalty += 0.5
            
            # Contraseñas hardcodeadas
            if 'password' in line.lower() and ('=' in line or ':' in line):
                if not line.strip().startswith('#'):
                    issues.append({
                        "line": i,
                        "severity": "high",
                        "type": "security",
                        "message": "Posible contraseña hardcodeada"
                    })
                    suggestions.append("Usar variables de entorno o archivos de configuración")
                    score_penalty += 1
        
        return issues, suggestions, min(score_penalty, 5)
    
    def _check_performance(self, code: str) -> Tuple[List, List, int]:
        """Verifica problemas de rendimiento"""
        issues = []
        suggestions = []
        score_penalty = 0
        
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Bucle dentro de bucle (O(n²))
            if 'for' in line and i + 1 < len(lines):
                next_line = lines[i + 1]
                if 'for' in next_line:
                    issues.append({
                        "line": i,
                        "severity": "medium",
                        "type": "performance",
                        "message": "Bucle anidado - Posible O(n²)"
                    })
                    suggestions.append("Considerar usar estructuras de datos más eficientes (set, dict)")
                    score_penalty += 0.5
            
            # Concatenación de strings en bucle
            if 'for' in line and '+' in line and 'str' in line:
                issues.append({
                    "line": i,
                    "severity": "medium",
                    "type": "performance",
                    "message": "Concatenación de strings en bucle"
                })
                suggestions.append("Usar '.join()' para concatenar múltiples strings")
                score_penalty += 0.5
        
        return issues, suggestions, min(score_penalty, 3)
    
    def _check_style(self, code: str) -> Tuple[List, List, int]:
        """Verifica estilo y convenciones PEP 8"""
        issues = []
        suggestions = []
        score_penalty = 0
        
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Línea muy larga (>79 caracteres)
            if len(line) > 79:
                issues.append({
                    "line": i,
                    "severity": "low",
                    "type": "style",
                    "message": f"Línea muy larga ({len(line)} > 79 caracteres)"
                })
                suggestions.append("Dividir línea larga en múltiples líneas")
                score_penalty += 0.2
            
            # Espacios en blanco al final
            if line.rstrip() != line:
                issues.append({
                    "line": i,
                    "severity": "low",
                    "type": "style",
                    "message": "Espacios en blanco al final de línea"
                })
                score_penalty += 0.1
            
            # Nombres en mayúsculas (constantes)
            if re.match(r'^[A-Z_]+$', line.strip().split('=')[0].strip()):
                if len(line.strip().split('=')[0]) > 1:
                    # Es constante, está bien
                    pass
        
        return issues, suggestions, min(score_penalty, 2)
    
    def _check_best_practices(self, code: str) -> Tuple[List, List, int]:
        """Verifica mejores prácticas"""
        issues = []
        suggestions = []
        score_penalty = 0
        
        lines = code.split('\n')
        has_main = False
        has_exception_handling = False
        
        for i, line in enumerate(lines, 1):
            # Falta if __name__ == "__main__"
            if 'if __name__ == "__main__"' in line:
                has_main = True
            
            # Try-except sin tipo de excepción
            if 'try:' in line and i + 1 < len(lines):
                next_lines = lines[i+1:i+3]
                if not any('except' in l for l in next_lines):
                    pass
                elif 'except:' in next_lines[0]:
                    issues.append({
                        "line": i,
                        "severity": "medium",
                        "type": "best_practice",
                        "message": "Except genérico - Captura todas las excepciones"
                    })
                    suggestions.append("Especificar tipo de excepción (except ValueError:)")
                    score_penalty += 0.5
            
            # Detectar manejo de excepciones
            if 'except' in line:
                has_exception_handling = True
        
        if not has_main:
            issues.append({
                "line": 0,
                "severity": "low",
                "type": "best_practice",
                "message": "Falta bloque 'if __name__ == \"__main__\"'"
            })
            suggestions.append("Agregar bloque main para permitir importación del módulo")
            score_penalty += 0.3
        
        if not has_exception_handling:
            issues.append({
                "line": 0,
                "severity": "medium",
                "type": "best_practice",
                "message": "Sin manejo de excepciones"
            })
            suggestions.append("Agregar try/except para manejar errores")
            score_penalty += 0.5
        
        return issues, suggestions, min(score_penalty, 3)
    
    def _check_documentation(self, code: str) -> Tuple[List, List, int]:
        """Verifica documentación"""
        issues = []
        suggestions = []
        score_penalty = 0
        
        lines = code.split('\n')
        has_module_docstring = False
        functions_without_docstring = []
        
        for i, line in enumerate(lines, 1):
            # Docstring del módulo
            if i == 1 and '"""' in line:
                has_module_docstring = True
            
            # Detectar funciones sin docstring
            if line.strip().startswith('def ') and not line.strip().startswith('def __'):
                # Buscar docstring en líneas siguientes
                has_docstring = False
                for j in range(i, min(i + 5, len(lines))):
                    if '"""' in lines[j] or "'''" in lines[j]:
                        has_docstring = True
                        break
                
                if not has_docstring:
                    func_name = line.split('(')[0].replace('def ', '').strip()
                    functions_without_docstring.append(func_name)
                    issues.append({
                        "line": i,
                        "severity": "low",
                        "type": "documentation",
                        "message": f"Función '{func_name}' sin docstring"
                    })
                    score_penalty += 0.2
        
        if not has_module_docstring:
            issues.append({
                "line": 1,
                "severity": "low",
                "type": "documentation",
                "message": "Módulo sin docstring"
            })
            suggestions.append("Agregar docstring al inicio del módulo")
            score_penalty += 0.3
        
        if functions_without_docstring:
            suggestions.append(f"Agregar docstrings a las funciones: {', '.join(functions_without_docstring[:3])}")
        
        return issues, suggestions, min(score_penalty, 2)
    
    def _generate_report(self, code: str, issues: List, suggestions: List, 
                         rating: float, quality: str) -> str:
        """Genera reporte formateado"""
        
        severity_icons = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📋 REPORTE DE REVISIÓN DE CÓDIGO              ║
╠══════════════════════════════════════════════════════════════════╣
║ Calidad: {quality:<52} ║
║ Puntaje: {rating:.1f}/10{' ' * (52 - len(f'Puntaje: {rating:.1f}/10'))}║
║ Problemas encontrados: {len(issues):<40} ║
║ Sugerencias: {len(suggestions):<43} ║
╠══════════════════════════════════════════════════════════════════╣
║                        PROBLEMAS ENCONTRADOS                      ║
╠══════════════════════════════════════════════════════════════════╣
"""
        
        for issue in issues[:10]:
            icon = severity_icons.get(issue.get("severity", "low"), "⚪")
            line_info = f"Línea {issue['line']}: " if issue.get("line") else ""
            report += f"║ {icon} {line_info}{issue['message'][:50]:<50} ║\n"
        
        if not issues:
            report += "║ ✅ No se encontraron problemas significativos              ║\n"
        
        report += f"""
╠══════════════════════════════════════════════════════════════════╣
║                        SUGERENCIAS DE MEJORA                       ║
╠══════════════════════════════════════════════════════════════════╣
"""
        
        for suggestion in suggestions[:5]:
            report += f"║ 💡 {suggestion[:55]:<55} ║\n"
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        
        return report


class CodeReviewerWrapper(CodeReviewerAgent):
    """Wrapper para usar como agente normal"""
    
    def __init__(self):
        super().__init__(name="CodeReviewer")
        self.keywords = ["revisar", "review", "código", "codigo", "calidad", "seguridad"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "revisa" in task_lower or "review" in task_lower:
            code = context.get("code", "") if context else ""
            if not code:
                return "Por favor, proporciona el código a revisar."
            
            result = await self.review_code(code)
            return result["report"]
        
        return f"""🔍 **Agente Revisor de Código**

Puedo revisar tu código y proporcionar feedback sobre:
- 🔒 Seguridad (eval, exec, hardcoded passwords)
- ⚡ Rendimiento (bucles anidados, optimizaciones)
- 📝 Estilo (PEP 8, convenciones)
- ✅ Mejores prácticas
- 📚 Documentación

**Ejemplo:** "Revisa este código: [código aquí]"

¿Qué código quieres que revise?"""