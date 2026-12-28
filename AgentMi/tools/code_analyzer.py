# tools/code_analyzer.py
import ast
import subprocess
from pathlib import Path

class CodeAnalyzer:
    @staticmethod
    def scan_python(filepath: str) -> dict:
        try:
            p1 = subprocess.run(["pylint", filepath, "--score", "n"], capture_output=True, text=True)
            p2 = subprocess.run(["flake8", filepath], capture_output=True, text=True)
            p3 = subprocess.run(["bandit", "-r", "-f", "json", filepath], capture_output=True, text=True)
            return {
                "pylint": p1.stdout,
                "flake8": p2.stdout,
                "bandit": p3.stdout
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def scan_js(filepath: str) -> dict:
        # Similar con eslint/node si está disponible
        return {"status": "pendiente de configuración local"}

    @staticmethod
    def analyze_own_codebase() -> dict:
        reports = {}
        base = Path(__file__).parent.parent
        for p in base.rglob("*.py"):
            if "__pycache__" in str(p) or p.name.startswith("test_"): continue
            reports[str(p)] = CodeAnalyzer.scan_python(str(p))
        return reports