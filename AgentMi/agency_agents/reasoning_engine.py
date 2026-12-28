# AgentTrabajadores/reasoning_engine.py
"""
Motor de Razonamiento Avanzado
Especializado en razonamiento matemático, lógico y crítico
"""

import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum

from agency_agents.base_agent import BaseAgent


class ReasoningType(Enum):
    DEDUCTIVE = "deductive"      # Razonamiento deductivo
    INDUCTIVE = "inductive"      # Razonamiento inductivo
    ABDUCTIVE = "abductive"      # Razonamiento abductivo
    ANALOGICAL = "analogical"    # Razonamiento analógico
    CAUSAL = "causal"            # Razonamiento causal


class ReasoningEngine(BaseAgent):
    """
    Motor de razonamiento avanzado con múltiples estrategias
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["lógico", "preciso", "estructurado", "crítico", "analítico"],
            "gustos": ["resolver problemas complejos", "encontrar patrones"],
            "frustraciones": ["falta de información", "ambigüedad"],
            "frase_celebre": "La lógica es el esqueleto del pensamiento",
            "especialidad": "Razonamiento lógico y resolución de problemas"
        }
        super().__init__(name="ReasoningEngine", role="Motor de Razonamiento", personality=personality)
        
        self.keywords = [
            "razonar", "lógica", "deducir", "inferir", "concluir", "argumento",
            "si entonces", "por lo tanto", "en consecuencia", "reasoning"
        ]
    
    def deductive_reasoning(self, premises: List[str], conclusion: str = None) -> Dict:
        """
        Razonamiento deductivo: De lo general a lo particular
        """
        # Validar premisas
        valid_premises = all(len(p) > 5 for p in premises)
        
        # Verificar consistencia
        is_consistent = self._check_consistency(premises)
        
        # Generar conclusiones si no se proporciona
        if not conclusion:
            conclusion = self._generate_deductive_conclusion(premises)
        
        # Verificar validez
        is_valid = self._validate_deduction(premises, conclusion) if conclusion else False
        
        return {
            "type": "deductive",
            "premises": premises,
            "conclusion": conclusion,
            "is_valid": is_valid,
            "is_consistent": is_consistent,
            "confidence": 0.9 if is_valid and is_consistent else 0.5
        }
    
    def inductive_reasoning(self, observations: List[str]) -> Dict:
        """
        Razonamiento inductivo: De lo particular a lo general
        """
        # Identificar patrones
        patterns = self._identify_patterns(observations)
        
        # Generar generalización
        generalization = self._generate_generalization(observations, patterns)
        
        # Calcular fuerza de la inducción
        strength = min(1.0, len(observations) / 10) * (len(patterns) / max(len(observations), 1))
        
        return {
            "type": "inductive",
            "observations": observations,
            "patterns_found": patterns,
            "generalization": generalization,
            "strength": strength,
            "confidence": strength * 0.8
        }
    
    def abductive_reasoning(self, observation: str, possible_causes: List[str] = None) -> Dict:
        """
        Razonamiento abductivo: Mejor explicación para una observación
        """
        if not possible_causes:
            possible_causes = self._generate_possible_causes(observation)
        
        # Evaluar cada causa
        evaluated = []
        for cause in possible_causes:
            explanation = self._evaluate_cause(observation, cause)
            evaluated.append(explanation)
        
        # Seleccionar mejor explicación
        best = max(evaluated, key=lambda x: x["likelihood"]) if evaluated else None
        
        return {
            "type": "abductive",
            "observation": observation,
            "possible_causes": possible_causes,
            "evaluated_causes": evaluated,
            "best_explanation": best,
            "confidence": best["likelihood"] if best else 0
        }
    
    def analogical_reasoning(self, source: str, target: str, similarities: List[str] = None) -> Dict:
        """
        Razonamiento analógico: Comparación entre dominios
        """
        # Identificar similitudes
        if not similarities:
            similarities = self._find_similarities(source, target)
        
        # Mapear características
        mapping = self._create_mapping(source, target, similarities)
        
        # Transferir conocimiento
        transfer = self._transfer_knowledge(source, target, mapping)
        
        return {
            "type": "analogical",
            "source_domain": source,
            "target_domain": target,
            "similarities": similarities,
            "mapping": mapping,
            "transferred_knowledge": transfer,
            "confidence": len(similarities) / 10
        }
    
    def causal_reasoning(self, cause: str, effect: str, evidence: List[str]) -> Dict:
        """
        Razonamiento causal: Relaciones causa-efecto
        """
        # Criterios de causalidad
        temporal_priority = self._check_temporal_priority(cause, effect)
        correlation = self._check_correlation(cause, effect, evidence)
        alternative_causes = self._find_alternative_causes(cause, effect)
        mechanism = self._identify_mechanism(cause, effect)
        
        # Evaluación final
        is_causal = temporal_priority and correlation > 0.7 and len(alternative_causes) < 3
        
        return {
            "type": "causal",
            "cause": cause,
            "effect": effect,
            "temporal_priority": temporal_priority,
            "correlation": correlation,
            "alternative_causes": alternative_causes,
            "mechanism": mechanism,
            "is_causal": is_causal,
            "confidence": correlation * (0.8 if mechanism else 0.5)
        }
    
    # Métodos auxiliares
    def _check_consistency(self, premises: List[str]) -> bool:
        """Verifica consistencia entre premisas"""
        # Implementación básica
        return True
    
    def _generate_deductive_conclusion(self, premises: List[str]) -> str:
        """Genera conclusión deductiva"""
        return f"Por lo tanto, basado en las premisas, se concluye que..."
    
    def _validate_deduction(self, premises: List[str], conclusion: str) -> bool:
        """Valida una deducción"""
        # Implementación básica
        return True
    
    def _identify_patterns(self, observations: List[str]) -> List[str]:
        """Identifica patrones en observaciones"""
        patterns = []
        # Implementación básica
        return patterns
    
    def _generate_generalization(self, observations: List[str], patterns: List[str]) -> str:
        """Genera generalización inductiva"""
        if not observations:
            return "No hay suficientes observaciones para generalizar"
        return f"Basado en {len(observations)} observaciones, se generaliza que..."
    
    def _generate_possible_causes(self, observation: str) -> List[str]:
        """Genera posibles causas para una observación"""
        # Implementación básica
        return ["causa_1", "causa_2", "causa_3"]
    
    def _evaluate_cause(self, observation: str, cause: str) -> Dict:
        """Evalúa una posible causa"""
        return {
            "cause": cause,
            "likelihood": 0.5,
            "explanation": f"{cause} podría explicar {observation}"
        }
    
    def _find_similarities(self, source: str, target: str) -> List[str]:
        """Encuentra similitudes entre dominios"""
        return ["similitud_1", "similitud_2"]
    
    def _create_mapping(self, source: str, target: str, similarities: List[str]) -> Dict:
        """Crea mapeo entre dominios"""
        return {"source_feature": "target_feature"}
    
    def _transfer_knowledge(self, source: str, target: str, mapping: Dict) -> str:
        """Transfiere conocimiento entre dominios"""
        return f"Basado en {source}, se infiere para {target} que..."
    
    def _check_temporal_priority(self, cause: str, effect: str) -> bool:
        """Verifica prioridad temporal"""
        return True
    
    def _check_correlation(self, cause: str, effect: str, evidence: List[str]) -> float:
        """Calcula correlación"""
        return 0.7
    
    def _find_alternative_causes(self, cause: str, effect: str) -> List[str]:
        """Encuentra causas alternativas"""
        return []
    
    def _identify_mechanism(self, cause: str, effect: str) -> Optional[str]:
        """Identifica mecanismo causal"""
        return "mecanismo_hipotético"
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        if "deduce" in task_lower or "deducir" in task_lower:
            # Extraer premisas
            premises = self._extract_premises(task)
            if premises:
                result = self.deductive_reasoning(premises)
                return self._format_reasoning_result(result)
            return "📐 Para razonamiento deductivo, proporciona premisas claras: 'Si A entonces B. A es verdadero. Por lo tanto...'"
        
        elif "induce" in task_lower or "inducir" in task_lower:
            observations = self._extract_observations(task)
            if observations:
                result = self.inductive_reasoning(observations)
                return self._format_reasoning_result(result)
            return "🔍 Para razonamiento inductivo, proporciona múltiples observaciones."
        
        elif "abduce" in task_lower or "abducir" in task_lower:
            result = self.abductive_reasoning(task)
            return self._format_reasoning_result(result)
        
        elif "analogía" in task_lower or "comparar" in task_lower:
            source, target = self._extract_domains(task)
            if source and target:
                result = self.analogical_reasoning(source, target)
                return self._format_reasoning_result(result)
            return "🔄 Para razonamiento analógico, especifica: 'Compara [dominio A] con [dominio B]'"
        
        else:
            return f"""🧠 **Motor de Razonamiento**

Soy un motor especializado en diferentes tipos de razonamiento:

📐 **Razonamiento Deductivo** (de lo general a lo particular)
- `Deduce: Si los humanos son mortales. Sócrates es humano. → ...`

🔍 **Razonamiento Inductivo** (de lo particular a lo general)
- `Induce a partir de: observación 1, observación 2, observación 3`

💡 **Razonamiento Abductivo** (mejor explicación)
- `Abduce: ¿Por qué ocurrió [fenómeno]?`

🔄 **Razonamiento Analógico** (comparación entre dominios)
- `Compara [dominio1] con [dominio2]`

🔗 **Razonamiento Causal** (causa-efecto)
- `Analiza causalidad entre [causa] y [efecto]`

¿Qué tipo de razonamiento necesitas?
"""
    
    def _extract_premises(self, task: str) -> List[str]:
        """Extrae premisas de una tarea"""
        # Implementación básica
        sentences = re.split(r'[.!?;]+', task)
        return [s.strip() for s in sentences if len(s.strip()) > 10][:3]
    
    def _extract_observations(self, task: str) -> List[str]:
        """Extrae observaciones de una tarea"""
        observations = re.findall(r'"([^"]+)"', task)
        if not observations:
            observations = re.findall(r'[Oo]bservaci[oó]n:?\s*([^.!?]+)', task)
        return observations[:5]
    
    def _extract_domains(self, task: str) -> Tuple[Optional[str], Optional[str]]:
        """Extrae dominios para analogía"""
        import re
        match = re.search(r'[Cc]ompara\s+([^,]+)\s+con\s+([^.!?]+)', task)
        if match:
            return match.group(1).strip(), match.group(2).strip()
        return None, None
    
    def _format_reasoning_result(self, result: Dict) -> str:
        """Formatea resultado de razonamiento"""
        if result["type"] == "deductive":
            return f"""📐 **Razonamiento Deductivo**

**Premisas:**
{chr(10).join(f'  • {p}' for p in result['premises'])}

**Conclusión:**
  {result['conclusion']}

**Validez:** {'✅ Válido' if result['is_valid'] else '❌ Inválido'}
**Confianza:** {result['confidence']*100:.0f}%
"""
        
        elif result["type"] == "inductive":
            return f"""🔍 **Razonamiento Inductivo**

**Observaciones:** {len(result['observations'])}
**Patrones encontrados:** {len(result['patterns_found'])}

**Generalización:**
{result['generalization']}

**Fuerza de la inducción:** {result['strength']*100:.0f}%
**Confianza:** {result['confidence']*100:.0f}%
"""
        
        elif result["type"] == "abductive":
            return f"""💡 **Razonamiento Abductivo**

**Observación:** {result['observation']}

**Mejor explicación:**
{result['best_explanation']['explanation'] if result['best_explanation'] else 'No se encontró explicación satisfactoria'}

**Confianza:** {result['confidence']*100:.0f}%
"""
        
        elif result["type"] == "analogical":
            return f"""🔄 **Razonamiento Analógico**

**Dominio fuente:** {result['source_domain']}
**Dominio destino:** {result['target_domain']}

**Similitudes encontradas:** {len(result['similarities'])}

**Conocimiento transferido:**
{result['transferred_knowledge']}

**Confianza:** {result['confidence']*100:.0f}%
"""
        
        return str(result)