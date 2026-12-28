# AgentTrabajadores/tester_agent.py
"""
Agente Tester / QA Automatizado
Escribe pruebas, ejecuta tests, genera reportes de calidad
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import ast
import re
from datetime import datetime


class SoftwareTester:
    """
    Agente especializado en pruebas de software
    Capacidades:
    - Generación de pruebas unitarias
    - Ejecución de tests
    - Análisis de cobertura
    - Detección de casos borde
    - Generación de reportes de calidad
    """
    
    def __init__(self, name: str = "Tester"):
        self.name = name
        self.role = "QA Engineer Senior"
        
        # Patrones de prueba
        self.test_patterns = {
            "unit": self._generate_unit_tests,
            "integration": self._generate_integration_tests,
            "edge_cases": self._generate_edge_case_tests,
            "performance": self._generate_performance_tests
        }
        
        # Historial de pruebas
        self.test_history = []
    
    async def generate_tests(self, code: str, test_type: str = "unit") -> str:
        """
        Genera pruebas automáticas para el código proporcionado
        test_type: unit, integration, edge_cases, performance
        """
        print(f"🧪 {self.name}: Generando pruebas {test_type}...")
        
        # Analizar código
        analysis = self._analyze_code_structure(code)
        
        # Generar pruebas según tipo
        generator = self.test_patterns.get(test_type, self._generate_unit_tests)
        tests = generator(code, analysis)
        
        # Formatear pruebas
        formatted_tests = self._format_test_file(tests, analysis)
        
        return formatted_tests
    
    def _analyze_code_structure(self, code: str) -> Dict:
        """Analiza estructura del código para generar pruebas"""
        analysis = {
            "functions": [],
            "classes": [],
            "imports": [],
            "complexity": "simple"
        }
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Extraer información de función
                    func_info = {
                        "name": node.name,
                        "args": [arg.arg for arg in node.args.args],
                        "has_return": any(isinstance(child, ast.Return) for child in ast.walk(node)),
                        "decorators": [self._get_decorator_name(d) for d in node.decorator_list]
                    }
                    analysis["functions"].append(func_info)
                
                elif isinstance(node, ast.ClassDef):
                    # Extraer información de clase
                    class_info = {
                        "name": node.name,
                        "methods": [m.name for m in node.body if isinstance(m, ast.FunctionDef) and not m.name.startswith('__')],
                        "has_init": any(isinstance(m, ast.FunctionDef) and m.name == '__init__' for m in node.body)
                    }
                    analysis["classes"].append(class_info)
                
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        analysis["imports"].append(alias.name)
                
                elif isinstance(node, ast.ImportFrom):
                    analysis["imports"].append(f"{node.module}.{node.names[0].name}")
            
            # Estimar complejidad
            func_count = len(analysis["functions"])
            if func_count > 10:
                analysis["complexity"] = "alta"
            elif func_count > 5:
                analysis["complexity"] = "media"
            
        except SyntaxError as e:
            analysis["error"] = str(e)
        
        return analysis
    
    def _get_decorator_name(self, decorator) -> str:
        """Obtiene nombre de decorador"""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Attribute):
            return decorator.attr
        return "unknown"
    
    def _generate_unit_tests(self, code: str, analysis: Dict) -> str:
        """Genera pruebas unitarias"""
        tests = []
        
        # Importar pytest
        tests.append("import pytest")
        tests.append("from pathlib import Path")
        tests.append("")
        
        # Generar pruebas para cada función
        for func in analysis["functions"]:
            if not func["name"].startswith('_'):
                tests.append(f"\nclass Test{func['name'].capitalize()}:")
                tests.append(f'    """Pruebas para la función {func["name"]}"""')
                tests.append("")
                
                # Prueba caso normal
                tests.append("    def test_normal_case(self):")
                tests.append(f'        """Prueba caso normal de {func["name"]}"""')
                tests.append("        # TODO: Implementar según lógica real")
                tests.append(f"        result = {func['name']}(*default_args)")
                tests.append("        assert result is not None")
                tests.append("")
                
                # Prueba caso borde
                tests.append("    def test_edge_case(self):")
                tests.append(f'        """Prueba casos borde de {func["name"]}"""')
                tests.append("        # Probar con valores límite")
                tests.append(f"        result = {func['name']}(*edge_args)")
                tests.append("        # Verificar comportamiento esperado")
                tests.append("")
                
                # Prueba manejo de errores
                if func.get("has_return", True):
                    tests.append("    def test_error_handling(self):")
                    tests.append(f'        """Prueba manejo de errores de {func["name"]}"""')
                    tests.append("        with pytest.raises(Exception):")
                    tests.append(f"            {func['name']}(*invalid_args)")
                    tests.append("")
        
        # Generar pruebas para cada clase
        for cls in analysis["classes"]:
            tests.append(f"\nclass Test{cls['name']}:")
            tests.append(f'    """Pruebas para la clase {cls["name"]}"""')
            tests.append("")
            
            tests.append("    @pytest.fixture")
            tests.append("    def instance(self):")
            tests.append(f'        """Crea instancia de {cls["name"]}"""')
            tests.append(f"        return {cls['name']}()")
            tests.append("")
            
            for method in cls["methods"]:
                tests.append(f"    def test_{method}(self, instance):")
                tests.append(f'        """Prueba el método {method}"""')
                tests.append(f"        result = instance.{method}()")
                tests.append("        assert result is not None")
                tests.append("")
        
        return "\n".join(tests)
    
    def _generate_integration_tests(self, code: str, analysis: Dict) -> str:
        """Genera pruebas de integración"""
        tests = []
        
        tests.append("import pytest")
        tests.append("from your_app import app, db")
        tests.append("")
        
        tests.append("@pytest.fixture")
        tests.append("def client():")
        tests.append('    """Cliente de pruebas para la API"""')
        tests.append("    app.config['TESTING'] = True")
        tests.append("    with app.test_client() as client:")
        tests.append("        yield client")
        tests.append("")
        
        tests.append("class TestIntegration:")
        tests.append('    """Pruebas de integración del sistema"""')
        tests.append("")
        
        tests.append("    def test_database_connection(self, client):")
        tests.append('        """Prueba conexión a base de datos"""')
        tests.append("        # Verificar que la base de datos responde")
        tests.append("        result = db.engine.execute('SELECT 1')")
        tests.append("        assert result.scalar() == 1")
        tests.append("")
        
        tests.append("    def test_api_response(self, client):")
        tests.append('        """Prueba respuesta de API principal"""')
        tests.append("        response = client.get('/')")
        tests.append("        assert response.status_code == 200")
        tests.append("")
        
        tests.append("    def test_end_to_end_flow(self, client):")
        tests.append('        """Prueba flujo completo usuario"""')
        tests.append("        # Crear recurso")
        tests.append("        # Consultar recurso")
        tests.append("        # Actualizar recurso")
        tests.append("        # Eliminar recurso")
        tests.append("        pass")
        
        return "\n".join(tests)
    
    def _generate_edge_case_tests(self, code: str, analysis: Dict) -> str:
        """Genera pruebas de casos borde"""
        tests = []
        
        tests.append("import pytest")
        tests.append("import sys")
        tests.append("")
        
        tests.append("class TestEdgeCases:")
        tests.append('    """Pruebas de casos límite y borde"""')
        tests.append("")
        
        # Valores límite comunes
        edge_cases = [
            ("empty_input", "Entrada vacía", "''"),
            ("null_input", "Entrada nula", "None"),
            ("max_value", "Valor máximo", "sys.maxsize"),
            ("min_value", "Valor mínimo", "-sys.maxsize - 1"),
            ("special_chars", "Caracteres especiales", '"!@#$%^&*()"'),
            ("large_input", "Entrada muy grande", "'x' * 10000"),
            ("unicode_input", "Entrada Unicode", '"áéíóúñÑ"'),
            ("negative_numbers", "Números negativos", "-1"),
            ("zero_value", "Cero", "0"),
            ("float_precision", "Precisión decimal", "0.0000001"),
        ]
        
        for case_name, description, value in edge_cases:
            tests.append(f"    def test_{case_name}(self):")
            tests.append(f'        """{description}"""')
            tests.append(f"        # Probar con {value}")
            tests.append("        # Verificar que el sistema maneja correctamente")
            tests.append("        pass")
            tests.append("")
        
        return "\n".join(tests)
    
    def _generate_performance_tests(self, code: str, analysis: Dict) -> str:
        """Genera pruebas de rendimiento"""
        tests = []
        
        tests.append("import pytest")
        tests.append("import time")
        tests.append("import statistics")
        tests.append("")
        
        tests.append("class TestPerformance:")
        tests.append('    """Pruebas de rendimiento y carga"""')
        tests.append("")
        
        tests.append("    @pytest.mark.performance")
        tests.append("    def test_response_time(self):")
        tests.append('        """Prueba tiempo de respuesta"""')
        tests.append("        start_time = time.time()")
        tests.append("        # TODO: Llamar a la función a probar")
        tests.append("        elapsed = time.time() - start_time")
        tests.append("        assert elapsed < 0.1  # Menos de 100ms")
        tests.append("")
        
        tests.append("    @pytest.mark.performance")
        tests.append("    def test_load_test(self):")
        tests.append('        """Prueba de carga con múltiples solicitudes"""')
        tests.append("        times = []")
        tests.append("        for _ in range(100):")
        tests.append("            start = time.time()")
        tests.append("            # TODO: Realizar operación")
        tests.append("            times.append(time.time() - start)")
        tests.append("")
        tests.append("        avg_time = statistics.mean(times)")
        tests.append("        p95_time = sorted(times)[int(len(times) * 0.95)]")
        tests.append("        print(f'Promedio: {avg_time:.3f}s, P95: {p95_time:.3f}s')")
        tests.append("        assert avg_time < 0.05")
        tests.append("")
        
        tests.append("    @pytest.mark.performance")
        tests.append("    def test_memory_usage(self):")
        tests.append('        """Prueba uso de memoria"""')
        tests.append("        import tracemalloc")
        tests.append("")
        tests.append("        tracemalloc.start()")
        tests.append("        # TODO: Ejecutar operación")
        tests.append("        current, peak = tracemalloc.get_traced_memory()")
        tests.append("        tracemalloc.stop()")
        tests.append("")
        tests.append("        print(f'Memoria: {current / 1024:.2f} KB, Pico: {peak / 1024:.2f} KB')")
        tests.append("        assert peak < 10 * 1024 * 1024  # Menos de 10MB")
        
        return "\n".join(tests)
    
    def _format_test_file(self, tests: str, analysis: Dict) -> str:
        """Formatea archivo de pruebas completo"""
        header = f'''"""
Pruebas generadas automáticamente para el módulo

Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Generado por: {self.name}
Estructura analizada: {len(analysis.get("functions", []))} funciones, {len(analysis.get("classes", []))} clases
"""

'''
        return header + tests
    
    async def run_tests(self, test_code: str, module_path: str = None) -> Dict[str, Any]:
        """
        Ejecuta pruebas y retorna resultados
        """
        print(f"▶️ {self.name}: Ejecutando pruebas...")
        
        results = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": [],
            "output": "",
            "coverage": None
        }
        
        # Guardar pruebas en archivo temporal
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            test_file = f.name
        
        try:
            # Ejecutar pytest
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', test_file, '-v', '--tb=short'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            results["output"] = result.stdout + result.stderr
            
            # Analizar resultados
            output = result.stdout
            
            # Contar pruebas
            passed_match = re.search(r'(\d+) passed', output)
            if passed_match:
                results["passed"] = int(passed_match.group(1))
            
            failed_match = re.search(r'(\d+) failed', output)
            if failed_match:
                results["failed"] = int(failed_match.group(1))
            
            results["total"] = results["passed"] + results["failed"]
            
            # Extraer errores
            error_lines = [line for line in output.split('\n') if 'FAILED' in line or 'ERROR' in line]
            results["errors"] = error_lines[:10]
            
        except subprocess.TimeoutExpired:
            results["errors"].append("Timeout: Las pruebas tomaron demasiado tiempo")
        except Exception as e:
            results["errors"].append(str(e))
        finally:
            # Limpiar archivo temporal
            Path(test_file).unlink(missing_ok=True)
        
        # Registrar en historial
        self.test_history.append({
            "timestamp": datetime.now().isoformat(),
            "total": results["total"],
            "passed": results["passed"],
            "failed": results["failed"]
        })
        
        return results
    
    async def detect_test_scenarios(self, code: str) -> List[Dict]:
        """
        Detecta escenarios de prueba basados en el código
        """
        scenarios = []
        
        # Detectar operaciones matemáticas
        if any(op in code for op in ['+', '-', '*', '/', '%']):
            scenarios.append({
                "type": "mathematical",
                "description": "Pruebas de operaciones matemáticas",
                "cases": ["positivos", "negativos", "cero", "división por cero"]
            })
        
        # Detectar operaciones con strings
        if any(op in code for op in ['.upper', '.lower', '.replace', '.split']):
            scenarios.append({
                "type": "string_operations",
                "description": "Pruebas de manipulación de strings",
                "cases": ["strings vacíos", "strings largos", "caracteres especiales"]
            })
        
        # Detectar operaciones de lista
        if any(op in code for op in ['.append', '.pop', '.remove', 'list']):
            scenarios.append({
                "type": "list_operations",
                "description": "Pruebas de operaciones con listas",
                "cases": ["lista vacía", "lista con un elemento", "lista grande"]
            })
        
        # Detectar operaciones con archivos
        if any(op in code for op in ['open(', '.read', '.write', 'file']):
            scenarios.append({
                "type": "file_operations",
                "description": "Pruebas de operaciones con archivos",
                "cases": ["archivo no existe", "archivo vacío", "archivo grande"]
            })
        
        # Detectar conexiones a API/BBDD
        if any(op in code for op in ['request', 'http', 'database', 'sql']):
            scenarios.append({
                "type": "external_services",
                "description": "Pruebas de servicios externos",
                "cases": ["timeout", "respuesta exitosa", "error 500", "mock responses"]
            })
        
        return scenarios
    
    async def quality_report(self, test_results: Dict, coverage_data: Dict = None) -> str:
        """
        Genera reporte de calidad basado en resultados de pruebas
        """
        total = test_results.get("total", 0)
        passed = test_results.get("passed", 0)
        failed = test_results.get("failed", 0)
        
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        # Determinar calidad
        if pass_rate >= 90:
            quality = "Excelente"
            icon = "🟢"
        elif pass_rate >= 70:
            quality = "Bueno"
            icon = "🟡"
        elif pass_rate >= 50:
            quality = "Aceptable"
            icon = "🟠"
        else:
            quality = "Necesita Mejora"
            icon = "🔴"
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📊 REPORTE DE CALIDAD DE SOFTWARE             ║
╠══════════════════════════════════════════════════════════════════╣
║ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                                 ║
║ Ejecutado por: {self.name}                                         ║
╠══════════════════════════════════════════════════════════════════╣
║                            RESULTADOS                             ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ {icon} Calidad general: {quality:<52} ║
║                                                                   ║
║ 📈 Tasa de éxito: {pass_rate:.1f}% ({passed}/{total}){' ' * (52 - len(f'Tasa de éxito: {pass_rate:.1f}% ({passed}/{total})'))}║
║ ❌ Pruebas fallidas: {failed:<51} ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                         RECOMENDACIONES                           ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        
        if failed > 0:
            report += "║ 🔧 Corregir pruebas fallidas antes de continuar                ║\n"
        
        if pass_rate < 80:
            report += "║ 📝 Agregar más pruebas para cubrir casos borde                  ║\n"
        
        if coverage_data:
            coverage = coverage_data.get("coverage", 0)
            report += f"║ 📊 Cobertura de código: {coverage:.1f}%{' ' * (50 - len(str(coverage)))}║\n"
            if coverage < 70:
                report += "║ ⚠️ Aumentar cobertura de pruebas a >70%                      ║\n"
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report


# Wrapper para sistema multiagente
class TesterAgent(SoftwareTester):
    """Wrapper para usar como agente normal"""
    
    def __init__(self):
        super().__init__(name="Tester")
        self.keywords = ["test", "prueba", "qa", "calidad", "cobertura"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "genera pruebas" in task_lower or "genera tests" in task_lower:
            code = context.get("code", "") if context else ""
            if not code:
                return "Por favor, proporciona el código para generar pruebas."
            
            test_type = "unit"
            if "integración" in task_lower or "integration" in task_lower:
                test_type = "integration"
            elif "casos borde" in task_lower or "edge" in task_lower:
                test_type = "edge_cases"
            elif "rendimiento" in task_lower or "performance" in task_lower:
                test_type = "performance"
            
            tests = await self.generate_tests(code, test_type)
            return f"✅ **Pruebas {test_type} generadas**\n\n```python\n{tests}\n```"
        
        elif "ejecuta pruebas" in task_lower or "run tests" in task_lower:
            test_code = context.get("test_code", "") if context else ""
            if not test_code:
                return "Por favor, proporciona el código de pruebas a ejecutar."
            
            results = await self.run_tests(test_code)
            
            return f"""🧪 **Resultados de Pruebas**

📊 **Resumen:**
• Total: {results['total']}
• ✅ Pasadas: {results['passed']}
• ❌ Fallidas: {results['failed']}

📈 **Tasa de éxito:** {(results['passed']/results['total']*100) if results['total'] > 0 else 0:.1f}%

{'🔴 **Errores encontrados:**' if results['errors'] else '✅ Sin errores críticos'}
{chr(10).join([f'  • {e[:100]}' for e in results['errors'][:5]]) if results['errors'] else ''}
"""
        
        elif "escenarios" in task_lower or "scenarios" in task_lower:
            code = context.get("code", "") if context else ""
            if not code:
                return "Proporciona código para detectar escenarios de prueba."
            
            scenarios = await self.detect_test_scenarios(code)
            
            return f
            """🎯 **Escenarios de Prueba Detectados**

{chr(10).join([f"**{s['type']}:** {s['description']}\n  Casos: {', '.join(s['cases'])}" for s in scenarios])}
"""
        
        else:
            return f"""🧪 **Agente Tester / QA**
            
Puedo ayudarte con la calidad de tu software:

📝 **Generar pruebas:**
  "Genera pruebas unitarias para este código: [código]"
  "Genera pruebas de integración"

▶️ **Ejecutar pruebas:**
  "Ejecuta estas pruebas: [código de pruebas]"

🎯 **Detectar escenarios:**
  "Qué escenarios de prueba necesito para este código"

📊 **Reporte de calidad:**
  "Genera reporte de calidad con estos resultados"

💡 **Ejemplo:**
  "Genera pruebas unitarias para una función que calcula el factorial"

¿Qué tipo de pruebas necesitas?"""