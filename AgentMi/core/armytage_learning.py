# core/armytage_learning.py
import json
from pathlib import Path
from typing import Dict
from datetime import datetime

class ArmytageLearner:
    """Módulo de aprendizaje para Armytage."""
    
    def __init__(self, memory_dir: Path):
        self.memory_file = memory_dir / "learning_memory.json"
        self.memory = self._load()
    
    def _load(self) -> Dict:
        if self.memory_file.exists():
            try:
                return json.loads(self.memory_file.read_text(encoding='utf-8'))
            except:
                pass
        return {"lessons": [], "stats": {"total_suggestions": 0, "applied": 0, "ignored": 0}}
    
    def _save(self):
        self.memory_file.write_text(json.dumps(self.memory, indent=2, ensure_ascii=False))
    
    def record_suggestion(self, file: str, suggestion: str, applied: bool = False):
        self.memory["lessons"].append({
            "file": file,
            "suggestion": suggestion[:500],
            "applied": applied,
            "timestamp": datetime.now().isoformat()
        })
        self.memory["stats"]["total_suggestions"] += 1
        if applied:
            self.memory["stats"]["applied"] += 1
        else:
            self.memory["stats"]["ignored"] += 1
        self._save()
    
    def get_feedback(self) -> str:
        stats = self.memory["stats"]
        return f"📊 Aprendizaje: {stats['applied']}/{stats['total_suggestions']} sugerencias aplicadas. Efectividad: {stats['applied']/max(1,stats['total_suggestions'])*100:.1f}%"