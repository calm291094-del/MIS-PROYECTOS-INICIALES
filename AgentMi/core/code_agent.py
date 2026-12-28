# core/code_agent.py
import ast
import re
import json
import logging
from typing import Dict, List, Any, Optional
from tools.local_llm import get_gemma_llm

logger = logging.getLogger(__name__)


class CodeAnalysisAgent:
    def __init__(self):
        try:
            self.llm = get_gemma_llm()
        except Exception as e:
            logger.error(f"Error cargando LLM: {e}")
            self.llm = None
        
        # Intentar cargar el CodeReviewerWrapper si está disponible
        self.reviewer = None
        try:
            from agency_agents.code_reviewer_agent import CodeReviewerWrapper
            self.reviewer = CodeReviewerWrapper()
            logger.info("CodeReviewerWrapper cargado para análisis de código")
        except ImportError:
            logger.info("CodeReviewerWrapper no disponible, usando análisis local")

    def analyze_syntax(self, code: str, language: str) -> List[Dict]:
        diagnostics = []
        if not code or not code.strip():
            return diagnostics
        if language == 'python':
            try:
                ast.parse(code)
            except SyntaxError as e:
                diagnostics.append({
                    'severity': 'error',
                    'line': e.lineno or 1,
                    'column': e.offset or 1,
                    'message': str(e).split('\n')[0]
                })
        try:
            diagnostics.extend(self._check_balanced_brackets(code))
        except:
            pass
        return diagnostics

    def _check_balanced_brackets(self, code: str) -> List[Dict]:
        diagnostics = []
        stack = []
        lines = code.split('\n')
        for i, line in enumerate(lines):
            line_num = i + 1
            for j, char in enumerate(line):
                if char in '({[':
                    stack.append((char, line_num, j + 1))
                elif char in ')}]':
                    if not stack:
                        diagnostics.append({
                            'severity': 'error',
                            'line': line_num,
                            'column': j + 1,
                            'message': f'Cierre "{char}" sin apertura'
                        })
                    else:
                        opening, _, _ = stack.pop()
                        if (opening == '(' and char != ')') or (opening == '[' and char != ']') or (opening == '{' and char != '}'):
                            diagnostics.append({
                                'severity': 'warning',
                                'line': line_num,
                                'column': j + 1,
                                'message': f'Cierre "{char}" no coincide con "{opening}"'
                            })
        for char, line_num, col in stack:
            diagnostics.append({
                'severity': 'error',
                'line': line_num,
                'column': col,
                'message': f'Apertura "{char}" no cerrada'
            })
        return diagnostics

    def analyze_for_common_mistakes(self, code: str, language: str) -> List[Dict]:
        # Puedes implementar más reglas aquí si quieres
        return []

    def analyze_with_llm(self, code: str, language: str) -> List[Dict]:
        """Analiza código usando LLM y siempre devuelve una lista de sugerencias (vacía si no hay)."""
        # Primero intentar con el CodeReviewerWrapper si está disponible
        if self.reviewer:
            try:
                # Asumiendo que review_code devuelve un dict con 'issues' y 'suggestions'
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                review_result = loop.run_until_complete(self.reviewer.review_code(code, language))
                loop.close()
                issues = review_result.get("issues", [])
                if issues:
                    suggestions = []
                    for issue in issues[:5]:
                        suggestions.append({
                            "title": f"Revisión: {issue.get('type', 'issue')}",
                            "description": issue.get("message", ""),
                            "code": "",
                            "severity": issue.get("severity", "info")
                        })
                    return suggestions
            except Exception as e:
                logger.error(f"Error usando CodeReviewerWrapper: {e}")

        # Fallback al LLM
        if self.llm is None:
            return [{
                'title': 'LLM no disponible',
                'description': 'El modelo de lenguaje no está cargado. Revisa la configuración.',
                'code': '',
                'severity': 'error'
            }]
        
        if len(code.strip()) < 20:
            return []

        prompt = f"""
        Eres un asistente de código experto. Analiza el siguiente código {language} y devuelve ÚNICAMENTE un JSON válido.
        No añadas texto antes ni después. Usa este formato exacto:
        {{"suggestions": [{{"title": "Problema detectado", "description": "Explicación y solución", "code": "código corregido (opcional)"}}]}}
        Si el código es correcto, devuelve {{"suggestions": []}}

        CÓDIGO:
        ```
        {code[:1500]}
        ```
        """
        
        try:
            response = self.llm.generate(prompt, max_tokens=800, temperature=0.3)
            logger.info(f"Respuesta del LLM: {response[:200]}...")
            
            response = response.strip()
            if response.startswith('```json'):
                response = response[7:]
            elif response.startswith('```'):
                response = response[3:]
            if response.endswith('```'):
                response = response[:-3]
            response = response.strip()
            
            start = response.find('{')
            end = response.rfind('}')
            if start != -1 and end != -1 and end > start:
                json_str = response[start:end+1]
                data = json.loads(json_str)
                suggestions = data.get('suggestions', [])
                valid = []
                for s in suggestions:
                    if isinstance(s, dict) and s.get('title') and s.get('description'):
                        title_low = s['title'].lower()
                        if 'título' in title_low or 'max' in title_low or 'caracteres' in title_low:
                            continue
                        valid.append({
                            'title': s['title'][:80],
                            'description': s['description'][:500],
                            'code': s.get('code', ''),
                            'severity': s.get('severity', 'info')
                        })
                if valid:
                    return valid
        except json.JSONDecodeError as e:
            logger.error(f"Error JSON: {e} - Respuesta: {response[:200]}")
        except Exception as e:
            logger.error(f"Error en analyze_with_llm: {e}")
        
        text_suggestions = self._extract_suggestions_from_text(response) if 'response' in locals() else []
        if text_suggestions:
            return text_suggestions
        
        return [{
            'title': 'Revisar el código manualmente',
            'description': 'El análisis automático no pudo identificar problemas. Por favor, revisa el código en busca de errores lógicos o de sintaxis.',
            'code': '',
            'severity': 'info'
        }]
    
    def _extract_suggestions_from_text(self, text: str) -> List[Dict]:
        suggestions = []
        lines = text.split('\n')
        current = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if re.match(r'^[\-\*\d+\.]\s*(.*)', line):
                if current:
                    suggestions.append(current)
                title = re.sub(r'^[\-\*\d+\.]\s*', '', line)[:60]
                current = {
                    'title': title,
                    'description': '',
                    'code': '',
                    'severity': 'info'
                }
            elif current:
                current['description'] += ' ' + line
        if current:
            suggestions.append(current)
        return suggestions

    def get_contextual_suggestions(self, code_snippet: str, language: str) -> List[Dict]:
        return []


_code_agent = None

def get_code_agent():
    global _code_agent
    if _code_agent is None:
        _code_agent = CodeAnalysisAgent()
    return _code_agent