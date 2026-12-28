# AgentTrabajadores/learning_from_models.py
"""
Agente que aprende de patrones de modelos como PaperClip, Claude
Implementa técnicas avanzadas de aprendizaje por refuerzo
"""

import random
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict


class AdvancedLearningAgent:
    """
    Agente con técnicas avanzadas de aprendizaje:
    - Chain of Thought (cadena de pensamiento)
    - Few-shot learning
    - Reflexión sobre errores
    - Aprendizaje por refuerzo con feedback
    """
    
    def __init__(self, name: str = "LearningAgent"):
        self.name = name
        self.role = "Agente de Aprendizaje Avanzado"
        
        # Memoria de ejemplos
        self.examples = {
            "code_generation": [],
            "error_correction": [],
            "optimization": []
        }
        
        # Cadena de pensamiento para problemas complejos
        self.chain_of_thought_examples = []
        
        # Recompensas por acciones
        self.rewards = defaultdict(float)
        
        # Cargar ejemplos
        self._load_examples()
    
    def _load_examples(self):
        """Carga ejemplos de aprendizaje"""
        # Ejemplos de código
        self.examples["code_generation"] = [
            {
                "input": "función para calcular fibonacci",
                "output": """
def fibonacci(n):
    \"\"\"Calcula el n-ésimo número de Fibonacci\"\"\"
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    else:
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b
"""
            },
            {
                "input": "clase para manejar usuarios",
                "output": """
class UserManager:
    def __init__(self):
        self.users = {}
    
    def add_user(self, user_id, name):
        if user_id not in self.users:
            self.users[user_id] = {"name": name, "created": datetime.now()}
            return True
        return False
    
    def get_user(self, user_id):
        return self.users.get(user_id)
"""
            }
        ]
        
        # Ejemplos de Chain of Thought
        self.chain_of_thought_examples = [
            {
                "problem": "Optimizar función que busca en lista grande",
                "thought": """Paso 1: Identificar que búsqueda lineal es O(n)
Paso 2: Considerar usar set() para búsqueda O(1)
Paso 3: Convertir lista a set si hay muchas búsquedas
Paso 4: Implementar set para búsquedas frecuentes""",
                "solution": "Usar set() en lugar de list para búsquedas repetidas"
            }
        ]
    
    async def chain_of_thought(self, problem: str) -> Dict[str, Any]:
        """
        Resuelve problemas usando Chain of Thought
        """
        print(f"🧠 {self.name}: Aplicando Chain of Thought al problema...")
        
        steps = []
        
        # Paso 1: Análisis del problema
        steps.append({
            "step": 1,
            "thought": f"Analizando el problema: {problem[:100]}...",
            "action": "Identificar tipo de problema y requisitos"
        })
        
        # Paso 2: Descomposición
        steps.append({
            "step": 2,
            "thought": "Descomponiendo el problema en partes más pequeñas",
            "action": "Dividir en subproblemas manejables"
        })
        
        # Paso 3: Búsqueda de soluciones similares
        similar = self._find_similar_problem(problem)
        if similar:
            steps.append({
                "step": 3,
                "thought": f"Encontrado problema similar: {similar['problem'][:100]}",
                "action": "Adaptar solución existente"
            })
        
        # Paso 4: Diseño de solución
        steps.append({
            "step": 4,
            "thought": "Diseñando solución paso a paso",
            "action": "Estructurar la implementación"
        })
        
        # Paso 5: Validación
        steps.append({
            "step": 5,
            "thought": "Validando la solución contra casos de prueba",
            "action": "Verificar corrección y eficiencia"
        })
        
        return {
            "problem": problem,
            "steps": steps,
            "solution": self._generate_solution(problem),
            "confidence": 0.85
        }
    
    def _find_similar_problem(self, problem: str) -> Optional[Dict]:
        """Busca problema similar en ejemplos"""
        problem_lower = problem.lower()
        
        for example in self.chain_of_thought_examples:
            if any(word in example["problem"].lower() for word in problem_lower.split()[:3]):
                return example
        
        return None
    
    def _generate_solution(self, problem: str) -> str:
        """Genera solución basada en el problema"""
        problem_lower = problem.lower()
        
        if "código" in problem_lower or "codigo" in problem_lower:
            return "```python\n# Solución implementada\ndef solution():\n    pass\n```"
        elif "error" in problem_lower:
            return "Analizar el error, identificar causa raíz, aplicar corrección"
        else:
            return "Proporcionar solución estructurada siguiendo buenas prácticas"
    
    async def few_shot_learning(self, task: str, examples: List[Dict]) -> str:
        """
        Aprendizaje con pocos ejemplos (Few-shot)
        """
        print(f"📚 {self.name}: Aprendiendo de {len(examples)} ejemplos...")
        
        # Analizar patrones de los ejemplos
        patterns = self._extract_patterns(examples)
        
        # Generar solución basada en patrones
        solution = self._apply_patterns(task, patterns)
        
        return solution
    
    def _extract_patterns(self, examples: List[Dict]) -> Dict:
        """Extrae patrones de ejemplos"""
        patterns = {
            "structure": [],
            "common_imports": [],
            "error_handling": False,
            "documentation_style": None
        }
        
        for example in examples:
            code = example.get("code", example.get("output", ""))
            if code:
                if "import" in code:
                    patterns["common_imports"].extend(re.findall(r'import (\w+)', code))
                if "try:" in code:
                    patterns["error_handling"] = True
                if '"""' in code or "'''" in code:
                    patterns["documentation_style"] = "docstring"
        
        return patterns
    
    def _apply_patterns(self, task: str, patterns: Dict) -> str:
        """Aplica patrones para generar solución"""
        solution = f"# Solución para: {task}\n\n"
        
        # Añadir imports comunes
        if patterns["common_imports"]:
            for imp in set(patterns["common_imports"]):
                solution += f"import {imp}\n"
            solution += "\n"
        
        # Estructura base
        solution += """def main():
    \"\"\"Función principal\"\"\"
    pass


if __name__ == "__main__":
    main()
"""
        
        return solution
    
    async def reinforce_from_feedback(self, action: str, outcome: str, score: float):
        """
        Aprendizaje por refuerzo con feedback
        """
        print(f"🎯 {self.name}: Reforzando aprendizaje con score {score}")
        
        # Actualizar recompensa
        self.rewards[action] = self.rewards[action] * 0.9 + score * 0.1
        
        # Guardar para futuras decisiones
        self._save_rewards()
        
        return f"Aprendizaje actualizado: {action} → score {score}"
    
    def _save_rewards(self):
        """Guarda recompensas"""
        reward_file = Path("./data/rewards.json")
        reward_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(reward_file, 'w', encoding='utf-8') as f:
            json.dump(dict(self.rewards), f, indent=2)


class LearningAgentWrapper(AdvancedLearningAgent):
    """Wrapper para usar como agente normal"""
    
    def __init__(self):
        super().__init__(name="LearningAgent")
        self.keywords = ["aprender", "mejorar", "optimizar", "enseñar", "entrenar"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "cadena de pensamiento" in task_lower or "chain of thought" in task_lower:
            result = await self.chain_of_thought(task)
            report = f"🧠 **Chain of Thought Analysis**\n\n"
            for step in result["steps"]:
                report += f"**Paso {step['step']}:** {step['thought']}\n   → {step['action']}\n\n"
            report += f"**Solución propuesta:** {result['solution']}\n**Confianza:** {result['confidence']*100}%"
            return report
        
        elif "ejemplo" in task_lower and context and "examples" in context:
            result = await self.few_shot_learning(task, context["examples"])
            return f"📚 **Few-shot Learning**\n\n{result}"
        
        else:
            return f"""🧠 **Agente de Aprendizaje Avanzado**

Técnicas disponibles:

1. **Chain of Thought (Cadena de Pensamiento)**
   - Descompone problemas complejos
   - Muestra razonamiento paso a paso
   - Ejemplo: "Usa cadena de pensamiento para optimizar algoritmo"

2. **Few-shot Learning**
   - Aprende de ejemplos
   - Generaliza patrones
   - Ejemplo: Proporciona ejemplos de código

3. **Reinforcement Learning**
   - Aprende de feedback
   - Mejora con el tiempo
   - Proporciona puntuación (0-10)

¿Cómo quieres que te ayude a aprender hoy?"""