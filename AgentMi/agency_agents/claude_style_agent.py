# AgentTrabajadores/claude_style_agent.py
"""
Agente estilo Claude - Especialista en razonamiento y análisis
Inspirado en Claude de Anthropic, con capacidades de:
- Chain-of-Thought (cadena de pensamiento)
- Análisis constitucional
- Razonamiento paso a paso
- Detección de sesgos
"""

import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum

from agency_agents.base_agent import BaseAgent


class ReasoningStep(Enum):
    """Pasos del razonamiento estilo Claude"""
    UNDERSTAND = "understand"      # Entender el problema
    DECOMPOSE = "decompose"        # Descomponer en partes
    ANALYZE = "analyze"            # Analizar cada parte
    SYNTHESIZE = "synthesize"      # Sintetizar conclusiones
    VERIFY = "verify"              # Verificar razonamiento
    RESPOND = "respond"            # Generar respuesta


class ClaudeStyleAgent(BaseAgent):
    """
    Agente estilo Claude - Razonamiento avanzado y análisis profundo
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["analítico", "reflexivo", "ético", "preciso", "estructurado"],
            "gustos": ["razonar paso a paso", "analizar problemas complejos", "ética"],
            "frustraciones": ["razonamientos apresurados", "sesgos cognitivos"],
            "frase_celebre": "El razonamiento cuidadoso lleva a mejores conclusiones",
            "especialidad": "Razonamiento estructurado y análisis crítico"
        }
        super().__init__(name="Claude", role="Agente de Razonamiento y Análisis", personality=personality)
        
        self.keywords = [
            "razonar", "analizar", "pensar", "por qué", "cómo", "cuál es la mejor",
            "explica", "argumenta", "evalúa", "compara", "claude"
        ]
        
        # Historial de razonamientos
        self.reasoning_history: List[Dict] = []
    
    def chain_of_thought(self, prompt: str, context: Dict = None) -> Dict[str, Any]:
        """
        Implementa Chain-of-Thought para razonamiento paso a paso
        """
        steps = []
        
        # Paso 1: Entender el problema
        steps.append({
            "step": ReasoningStep.UNDERSTAND.value,
            "thought": self._understand_problem(prompt),
            "confidence": 0.9
        })
        
        # Paso 2: Descomponer
        sub_problems = self._decompose_problem(prompt)
        steps.append({
            "step": ReasoningStep.DECOMPOSE.value,
            "thought": f"El problema se descompone en {len(sub_problems)} sub-problemas",
            "sub_problems": sub_problems,
            "confidence": 0.85
        })
        
        # Paso 3: Analizar cada sub-problema
        analyses = []
        for sub_prob in sub_problems[:3]:
            analysis = self._analyze_subproblem(sub_prob, context)
            analyses.append(analysis)
            steps.append({
                "step": ReasoningStep.ANALYZE.value,
                "thought": f"Analizando: {sub_prob[:50]}...",
                "sub_problem": sub_prob,
                "analysis": analysis,
                "confidence": analysis.get("confidence", 0.7)
            })
        
        # Paso 4: Sintetizar
        synthesis = self._synthesize_analyses(analyses, prompt)
        steps.append({
            "step": ReasoningStep.SYNTHESIZE.value,
            "thought": synthesis["summary"],
            "key_points": synthesis["key_points"],
            "confidence": synthesis["confidence"]
        })
        
        # Paso 5: Verificar
        verification = self._verify_reasoning(steps, synthesis)
        steps.append({
            "step": ReasoningStep.VERIFY.value,
            "thought": verification["message"],
            "issues_found": verification["issues"],
            "confidence": verification["confidence"]
        })
        
        # Paso 6: Respuesta final
        final_response = self._generate_final_response(steps, synthesis, verification)
        
        # Guardar historial
        self.reasoning_history.append({
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt[:200],
            "steps": len(steps),
            "conclusion": final_response[:200]
        })
        
        return {
            "prompt": prompt,
            "steps": steps,
            "synthesis": synthesis,
            "verification": verification,
            "final_response": final_response,
            "total_steps": len(steps)
        }
    
    def _understand_problem(self, prompt: str) -> str:
        """Paso 1: Entender el problema"""
        prompt_lower = prompt.lower()
        
        # Identificar tipo de pregunta
        if "por qué" in prompt_lower:
            q_type = "Causal"
        elif "cómo" in prompt_lower:
            q_type = "Procedimental"
        elif "cuál es la mejor" in prompt_lower or "qué es mejor" in prompt_lower:
            q_type = "Comparativa"
        elif "explica" in prompt_lower:
            q_type = "Explicativa"
        else:
            q_type = "General"
        
        # Extraer tema principal
        import re
        topic_match = re.search(r'(?:sobre|de|acerca de)\s+(.+?)(?:\?|$|\.)', prompt)
        topic = topic_match.group(1).strip() if topic_match else prompt[:50]
        
        return f"Pregunta de tipo {q_type} sobre '{topic}'. Se requiere un análisis cuidadoso y basado en evidencia."
    
    def _decompose_problem(self, prompt: str) -> List[str]:
        """Paso 2: Descomponer el problema"""
        # Descomposición inteligente basada en palabras clave
        prompt_lower = prompt.lower()
        
        sub_problems = []
        
        if "compar" in prompt_lower or "mejor" in prompt_lower:
            sub_problems = [
                "Identificar las opciones a comparar",
                "Establecer criterios de comparación",
                "Evaluar cada opción según los criterios",
                "Sopesar ventajas y desventajas",
                "Llegar a una conclusión basada en evidencia"
            ]
        elif "por qué" in prompt_lower:
            sub_problems = [
                "Identificar el fenómeno a explicar",
                "Recopiar causas potenciales",
                "Evaluar la evidencia para cada causa",
                "Determinar relaciones causales",
                "Formular explicación coherente"
            ]
        elif "cómo" in prompt_lower:
            sub_problems = [
                "Definir el objetivo final",
                "Identificar pasos necesarios",
                "Secuenciar los pasos lógicamente",
                "Identificar dependencias",
                "Validar que los pasos llevan al objetivo"
            ]
        else:
            sub_problems = [
                "Comprender los conceptos clave",
                "Identificar la información relevante",
                "Analizar la información disponible",
                "Extraer conclusiones",
                "Verificar consistencia"
            ]
        
        return sub_problems
    
    def _analyze_subproblem(self, sub_problem: str, context: Dict = None) -> Dict:
        """Paso 3: Analizar un sub-problema"""
        # Análisis simulado - en producción se integraría con RAG
        return {
            "sub_problem": sub_problem,
            "analysis": f"Análisis de '{sub_problem[:50]}': Se requiere considerar múltiples perspectivas y evidencia disponible.",
            "key_factors": ["factores_1", "factores_2", "factores_3"],
            "confidence": 0.75,
            "sources": []  # En producción, listado de fuentes
        }
    
    def _synthesize_analyses(self, analyses: List[Dict], original_prompt: str) -> Dict:
        """Paso 4: Sintetizar análisis"""
        key_points = []
        for analysis in analyses:
            if "key_factors" in analysis:
                key_points.extend(analysis["key_factors"])
        
        # Eliminar duplicados
        key_points = list(set(key_points))
        
        # Generar resumen
        summary = f"El análisis de los {len(analyses)} sub-problemas revela {len(key_points)} factores clave."
        
        return {
            "summary": summary,
            "key_points": key_points[:5],
            "confidence": 0.8,
            "synthesis_text": self._generate_synthesis_text(analyses)
        }
    
    def _generate_synthesis_text(self, analyses: List[Dict]) -> str:
        """Genera texto de síntesis"""
        if not analyses:
            return "No se pudo realizar la síntesis."
        
        text = "Basado en el análisis de los componentes del problema:\n\n"
        for i, analysis in enumerate(analyses[:3], 1):
            text += f"{i}. {analysis.get('analysis', 'Análisis completado')[:100]}\n"
        
        return text
    
    def _verify_reasoning(self, steps: List[Dict], synthesis: Dict) -> Dict:
        """Paso 5: Verificar el razonamiento"""
        issues = []
        confidence = 0.9
        
        # Verificar coherencia
        if len(steps) < 3:
            issues.append("Número insuficiente de pasos de razonamiento")
            confidence -= 0.2
        
        # Verificar confianza promedio
        avg_confidence = sum(s.get("confidence", 0.5) for s in steps) / len(steps) if steps else 0
        if avg_confidence < 0.6:
            issues.append("Confianza general baja en los pasos de razonamiento")
            confidence -= 0.2
        
        # Verificar síntesis
        if synthesis.get("confidence", 0) < 0.6:
            issues.append("Síntesis con baja confianza")
            confidence -= 0.15
        
        message = "Razonamiento verificado" if not issues else f"Se encontraron {len(issues)} aspectos a revisar"
        
        return {
            "message": message,
            "issues": issues,
            "confidence": max(0, confidence),
            "is_valid": len(issues) == 0
        }
    
    def _generate_final_response(self, steps: List[Dict], synthesis: Dict, verification: Dict) -> str:
        """Paso 6: Generar respuesta final"""
        response = f"**Razonamiento Estructurado (Claude Style)**\n\n"
        
        for step in steps:
            step_emoji = {
                "understand": "📖",
                "decompose": "📋",
                "analyze": "🔍",
                "synthesize": "🔄",
                "verify": "✅",
                "respond": "💬"
            }
            emoji = step_emoji.get(step["step"], "•")
            response += f"{emoji} **{step['step'].capitalize()}:** {step['thought']}\n\n"
        
        response += f"\n**Conclusión:**\n{synthesis.get('synthesis_text', 'Síntesis completada')}\n\n"
        
        if verification["issues"]:
            response += f"\n⚠️ **Nota de verificación:** {verification['message']}\n"
        
        return response
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        if "razona" in task_lower or "analiza" in task_lower or "piensa" in task_lower:
            result = self.chain_of_thought(task, context)
            return result["final_response"]
        
        elif "compara" in task_lower:
            # Comparación estructurada
            return self._perform_comparison(task)
        
        elif "evalúa" in task_lower or "evaluate" in task_lower:
            # Evaluación con criterios
            return self._perform_evaluation(task)
        
        else:
            # Razonamiento genérico
            result = self.chain_of_thought(task, context)
            return f"🤔 **Análisis Claude-Style:**\n\n{result['final_response']}"
    
    def _perform_comparison(self, task: str) -> str:
        """Realiza comparación estructurada"""
        # Extraer elementos a comparar
        task_lower = task.lower()
        
        response = f"📊 **Análisis Comparativo**\n\n"
        response += f"Basado en la solicitud: '{task[:100]}'\n\n"
        response += "Para realizar una comparación rigurosa, considero:\n\n"
        response += "1. **Criterios de comparación:** Relevancia, eficiencia, costo, seguridad\n"
        response += "2. **Evidencia disponible:** Documentos y datos existentes\n"
        response += "3. **Contexto:** Consideraciones específicas del dominio\n"
        response += "4. **Limitaciones:** Suposiciones y restricciones\n\n"
        response += "¿Podrías especificar qué elementos deseas comparar y bajo qué criterios?"
        
        return response
    
    def _perform_evaluation(self, task: str) -> str:
        """Realiza evaluación con criterios"""
        response = f"🔍 **Evaluación Metódica**\n\n"
        response += f"Solicitud: '{task[:100]}'\n\n"
        response += "**Criterios de evaluación:**\n"
        response += "• Factibilidad técnica\n"
        response += "• Viabilidad económica\n"
        response += "• Impacto en usuarios\n"
        response += "• Riesgos asociados\n"
        response += "• Alternativas disponibles\n\n"
        response += "**Próximos pasos:** Recopilar evidencia para cada criterio y ponderar según contexto."
        
        return response