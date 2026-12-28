# bases/self_adaptive_seal.py
"""
Modelo auto-adaptativo basado en SEAL (MIT).
Genera auto-ediciones para mejorar permanentemente su rendimiento.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import random


class SelfAdaptiveModel:
    """
    Modelo que se auto-ajusta basado en interacciones previas.
    Basado en investigación del MIT: Self-Adaptive Language Models.
    """
    
    def __init__(self, model_name: str = "agent_model"):
        self.model_name = model_name
        self.model_file = Path(f"./data/seal/{model_name}_state.json")
        self.model_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Estado del modelo (parámetros aprendidos)
        self.weights: Dict[str, float] = {}       # peso de diferentes estrategias
        self.rules: List[Dict] = []               # reglas aprendidas
        self.self_edits: List[Dict] = []          # auto-ediciones aplicadas
        self.perf_history: List[Dict] = []        # historial de rendimiento
        self.version = 0
        
        self._load()
    
    def _load(self):
        if self.model_file.exists():
            try:
                data = json.loads(self.model_file.read_text(encoding='utf-8'))
                self.weights = data.get("weights", {})
                self.rules = data.get("rules", [])
                self.self_edits = data.get("self_edits", [])
                self.perf_history = data.get("perf_history", [])
                self.version = data.get("version", 0)
            except:
                pass
    
    def _save(self):
        data = {
            "weights": self.weights,
            "rules": self.rules[-200:],
            "self_edits": self.self_edits[-100:],
            "perf_history": self.perf_history[-200:],
            "version": self.version,
            "last_update": datetime.now().isoformat()
        }
        self.model_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def generate_self_edits(self, interaction: Dict[str, Any]) -> List[Dict]:
        """
        Genera auto-ediciones basadas en una interacción.
        """
        edits = []
        
        # Aprender de errores
        if "error" in interaction and interaction["error"]:
            edits.append({
                "type": "rule_addition",
                "trigger": interaction.get("context", "")[:100],
                "action": f"Evitar: {interaction['error'][:100]}",
                "confidence": 0.6,
                "timestamp": datetime.now().isoformat()
            })
        
        # Aprender de éxitos
        if interaction.get("success", False):
            pattern = self._extract_pattern(interaction.get("query", ""))
            if pattern:
                current = self.weights.get(pattern, 0.5)
                edits.append({
                    "type": "weight_update",
                    "parameter": pattern,
                    "old_value": current,
                    "new_value": min(1.0, current + 0.05),
                    "delta": 0.05,
                    "confidence": 0.8
                })
        
        # Auto-edición general para mejora continua
        if len(self.perf_history) > 10:
            recent_perf = [p.get("score", 0) for p in self.perf_history[-10:]]
            avg_perf = sum(recent_perf) / len(recent_perf)
            
            if avg_perf < 0.5:
                # Rendimiento bajo - ajustar estrategias
                edits.append({
                    "type": "strategy_adjustment",
                    "action": "increase_exploration",
                    "confidence": 0.7,
                    "reason": "performance_drop"
                })
        
        return edits
    
    def _extract_pattern(self, query: str) -> Optional[str]:
        """Extrae patrón de aprendizaje de una consulta"""
        common_patterns = {
            "salario": "tema_laboral",
            "ley": "tema_legal",
            "código": "tema_legal",
            "inversión": "tema_economico",
            "negocio": "tema_economico",
            "red": "tema_tecnico",
            "virus": "tema_seguridad",
            "contrato": "tema_legal",
            "impuesto": "tema_economico"
        }
        
        query_lower = query.lower()
        for key, pattern in common_patterns.items():
            if key in query_lower:
                return pattern
        
        return None
    
    def apply_edits(self, edits: List[Dict]) -> int:
        """
        Aplica auto-ediciones y cuenta cuántas se aplicaron.
        """
        applied = 0
        
        for edit in edits:
            if edit["type"] == "rule_addition":
                # Verificar si la regla ya existe
                if not any(r.get("trigger") == edit["trigger"] for r in self.rules):
                    self.rules.append({
                        "trigger": edit["trigger"],
                        "action": edit["action"],
                        "confidence": edit["confidence"],
                        "created": datetime.now().isoformat(),
                        "hit_count": 0
                    })
                    applied += 1
                    self.self_edits.append(edit)
            
            elif edit["type"] == "weight_update":
                param = edit["parameter"]
                self.weights[param] = edit["new_value"]
                applied += 1
                self.self_edits.append(edit)
            
            elif edit["type"] == "strategy_adjustment":
                self.weights["exploration_rate"] = 0.3
                applied += 1
        
        if applied:
            self.version += 1
            self._save()
        
        return applied
    
    def predict_best_strategy(self, query: str) -> Dict[str, Any]:
        """
        Predice la mejor estrategia basada en pesos aprendidos.
        """
        strategy = {
            "primary_action": "search_documents",
            "alternative_action": "ask_other_agents",
            "confidence": 0.5,
            "relevant_rules": [],
            "exploration": False
        }
        
        # Buscar reglas aplicables
        for rule in self.rules:
            if rule["trigger"] and rule["trigger"].lower() in query.lower():
                strategy["relevant_rules"].append(rule["action"])
                strategy["confidence"] = max(strategy["confidence"], rule["confidence"])
                rule["hit_count"] = rule.get("hit_count", 0) + 1
        
        # Ajustar basado en pesos
        pattern = self._extract_pattern(query)
        if pattern and pattern in self.weights:
            weight = self.weights[pattern]
            strategy["confidence"] = min(1.0, strategy["confidence"] + (weight - 0.5))
            
            if pattern == "tema_legal" and weight > 0.7:
                strategy["primary_action"] = "search_legal_documents"
            elif pattern == "tema_economico" and weight > 0.7:
                strategy["primary_action"] = "economic_analysis"
            elif pattern == "tema_tecnico" and weight > 0.7:
                strategy["primary_action"] = "technical_diagnostic"
        
        # Decidir si explorar (aprender nuevas estrategias)
        exploration_rate = self.weights.get("exploration_rate", 0.1)
        if random.random() < exploration_rate:
            strategy["exploration"] = True
            strategy["primary_action"] = "explore_new_strategy"
        
        self._save()
        return strategy
    
    def evaluate_performance(self, prediction: Dict, actual_outcome: Dict) -> float:
        """
        Evalúa rendimiento y actualiza historial.
        """
        score = 0.0
        
        if actual_outcome.get("success", False):
            score = 1.0
        elif actual_outcome.get("partial", False):
            score = 0.5
        else:
            score = 0.0
        
        # Bonus por velocidad
        duration = actual_outcome.get("duration", 0)
        if duration < 1.0:
            score = min(1.0, score + 0.1)
        elif duration > 5.0:
            score = max(0.0, score - 0.1)
        
        self.perf_history.append({
            "timestamp": datetime.now().isoformat(),
            "prediction": prediction.get("primary_action"),
            "score": score,
            "duration": duration
        })
        
        # Mantener historial manejable
        if len(self.perf_history) > 200:
            self.perf_history = self.perf_history[-200:]
        
        # Auto-mejora periódica
        if len(self.perf_history) % 20 == 0:
            self._auto_improve()
        
        self._save()
        return score
    
    def _auto_improve(self):
        """
        Auto-mejora basada en historial reciente.
        """
        recent = self.perf_history[-20:]
        if not recent:
            return
        
        avg_score = sum(p["score"] for p in recent) / len(recent)
        
        if avg_score < 0.4:
            # Rendimiento bajo - generar muchas auto-ediciones
            edits = self.generate_self_edits({"context": "performance_below_threshold"})
            self.apply_edits(edits)
        elif avg_score > 0.8:
            # Rendimiento alto - reforzar estrategias exitosas
            for p in recent:
                if p["score"] == 1.0:
                    pattern = self._extract_pattern(p.get("query", ""))
                    if pattern:
                        current = self.weights.get(pattern, 0.5)
                        self.weights[pattern] = min(1.0, current + 0.02)
    
    def get_stats(self) -> Dict:
        """Estadísticas del modelo"""
        return {
            "version": self.version,
            "total_weights": len(self.weights),
            "total_rules": len(self.rules),
            "total_self_edits": len(self.self_edits),
            "total_interactions": len(self.perf_history),
            "avg_performance": sum(p["score"] for p in self.perf_history[-50:]) / max(len(self.perf_history[-50:]), 1) if self.perf_history else 0
        }