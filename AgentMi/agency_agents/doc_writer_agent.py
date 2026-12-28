### AgentTrabajadores/doc_writer_agent.py
"""
Agente Documentador de Software
Genera documentación automática, docstrings, README, guías de usuario y API docs
"""
import ast
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

class DocumentationWriter:
    """
    Agente especializado en documentación
    Capacidades:
    - Generación de docstrings automáticos
    - Creación de README.md
    - Documentación de API
    - Guías de usuario
    - Mantenimiento de CHANGELOG
    """
    def __init__(self, name: str = "DocWriter"):
        self.name = name
        self.role = "Documentation Specialist"
        self.documented_projects = []

    async def generate_docstrings(self, code: str) -> str:
        """Genera docstrings para funciones y clases en el código"""
        print(f"📝 {self.name}: Generando docstrings...")
        lines = code.split('\n')
        result = []
        i = 0
        while i < len(lines):
            line = lines[i]
            result.append(line)
            
            # Detectar función sin docstring
            if line.strip().startswith('def ') and not line.strip().startswith('def __'):
                has_docstring = False
                for j in range(i + 1, min(i + 3, len(lines))):
                    if '"""' in lines[j] or "'''" in lines[j]:
                        has_docstring = True
                        break
                if not has_docstring:
                    func_name = self._extract_function_name(line)
                    params = self._extract_parameters(line)
                    docstring = self._create_function_docstring(func_name, params)
                    indent = len(line) - len(line.lstrip())
                    spaces = ' ' * (indent + 4)
                    result.append(f'{spaces}"""')
                    for doc_line in docstring.split('\n'):
                        result.append(f'{spaces}{doc_line}')
                    result.append(f'{spaces}"""')
            
            # Detectar clase sin docstring
            elif line.strip().startswith('class '):
                has_docstring = False
                for j in range(i + 1, min(i + 3, len(lines))):
                    if '"""' in lines[j] or "'''" in lines[j]:
                        has_docstring = True
                        break
                if not has_docstring:
                    class_name = self._extract_class_name(line)
                    docstring = self._create_class_docstring(class_name)
                    indent = len(line) - len(line.lstrip())
                    spaces = ' ' * (indent + 4)
                    result.append(f'{spaces}"""')
                    for doc_line in docstring.split('\n'):
                        result.append(f'{spaces}{doc_line}')
                    result.append(f'{spaces}"""')
            i += 1
        return '\n'.join(result)

    def _extract_function_name(self, line: str) -> str:
        match = re.search(r'def\s+(\w+)', line)
        return match.group(1) if match else "funcion"

    def _extract_parameters(self, line: str) -> List[str]:
        match = re.search(r'def\s+\w+\((.*?)\)', line)
        if match:
            params = [p.strip() for p in match.group(1).split(',')]
            return [p for p in params if p not in ['self', 'cls', '']]
        return []

    def _extract_class_name(self, line: str) -> str:
        match = re.search(r'class\s+(\w+)', line)
        return match.group(1) if match else "Clase"

    def _create_function_docstring(self, func_name: str, params: List[str]) -> str:
        docstring = f"{func_name}.\n"
        if params:
            docstring += "Args:\n"
            for param in params:
                default = "" if '=' not in param else f" (default: {param.split('=')[1].strip()})"
                param_name = param.split('=')[0].strip()
                docstring += f"    {param_name}: Descripción del parámetro{default}\n"
            docstring += "\nReturns:\n    Descripción del valor retornado\n"
        return docstring

    def _create_class_docstring(self, class_name: str) -> str:
        return f"{class_name}.\nDescripción principal de la clase y su propósito."

    async def generate_readme(self, project_name: str, description: str,
                              features: List[str], installation: str,
                              usage: str) -> str:
        print(f"📖 {self.name}: Generando README para {project_name}...")
        readme = f"""# {project_name}
## 📋 Descripción
{description}
## ✨ Características
"""
        for feature in features:
            readme += f"- {feature}\n"
        
        readme += f"""
## 🚀 Instalación
```bash
{installation}
```
## 📖 Uso
```python
{usage}
```
## 🤝 Contribuir
1. Fork el proyecto
2. Crear rama feature
3. Commit cambios
4. Push a la rama
5. Abrir Pull Request
"""
        return readme

    async def generate_api_docs(self, endpoints: List[Dict]) -> str:
        print(f"🔌 {self.name}: Generando documentación API...")
        docs = """# API Documentation
Base URL: /api/v1

## Autenticación
```http
Authorization: Bearer <token>
```

## Endpoints
"""
        # Aquí se arregló el error 'endpoints is not defined'
        for endpoint in endpoints:
            method = endpoint.get('method', 'GET')
            path = endpoint.get('path', '/')
            description = endpoint.get('description', 'Descripción del endpoint')
            docs += f"\n### {method} {path}\n{description}\n"
            
            if 'params' in endpoint:
                docs += "| Param | Type | Required | Description |\n|---|---|---|---|\n"
                for param in endpoint['params']:
                    docs += f"| {param.get('name')} | {param.get('type')} | {param.get('required')} | {param.get('description')} |\n"
            docs += "\n"
        return docs

    async def generate_user_guide(self, title: str, steps: List[Dict]) -> str:
        guide = f"# {title}\n\n"
        for i, step in enumerate(steps, 1):
            guide += f"## Paso {i}: {step.get('title', 'Paso')}\n{step.get('description', '')}\n\n"
            if 'command' in step:
                guide += f"```bash\n{step['command']}\n```\n\n"
            if 'expected' in step:
                guide += f"**Resultado esperado:** {step['expected']}\n\n"
        return guide

    async def generate_contributing(self, project_name: str) -> str:
        print(f"🤝 {self.name}: Generando guía de contribución...")
        return f"""# Guía de Contribución - {project_name}
## 🎯 Cómo contribuir
1. Reportar Bugs
2. Sugerir Features
3. Código (PEP 8, Tests, Docs)

## 🔧 Configuración Local
```bash
git clone ...
pip install -r requirements-dev.txt
```
"""

    async def generate_changelog(self, version: str, changes: List[Dict]) -> str:
        print(f"📋 {self.name}: Generando changelog para v{version}...")
        changelog = f"# Changelog\n[{version}] - {datetime.now().strftime('%Y-%m-%d')}\n"
        for change in changes:
            type_tag = change.get('type', 'added').upper()
            changelog += f"### {type_tag}\n- {change.get('description', '')}\n"
        return changelog


class DocWriterAgent(DocumentationWriter):
    """Wrapper para usar como agente normal en el sistema multiagente"""
    def __init__(self):
        super().__init__(name="DocWriter")
        self.keywords = ["documentación", "readme", "docstring", "changelog", "guía", "api docs"]

    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "docstring" in task_lower:
            code = context.get("code", "") if context else ""
            if not code:
                return "Por favor, proporciona el código para generar docstrings."
            result = await self.generate_docstrings(code)
            return f"✅ **Docstrings generados:**\n```python\n{result}\n```"
        
        elif "readme" in task_lower:
            project = context.get("project", "Mi Proyecto")
            desc = context.get("description", "Descripción del proyecto")
            feats = context.get("features", ["Función A", "Función B"])
            inst = context.get("installation", "pip install requirements.txt")
            use = context.get("usage", "python main.py")
            result = await self.generate_readme(project, desc, feats, inst, use)
            return f"📖 **README generado para {project}:**\n```markdown\n{result}\n```"
        
        elif "api" in task_lower and "docs" in task_lower:
            endpoints = context.get("endpoints", []) if context else []
            if not endpoints:
                return "🔌 Para documentar la API, proporciona una lista de endpoints en el contexto."
            result = await self.generate_api_docs(endpoints)
            return f"✅ **Documentación API:**\n```markdown\n{result}\n```"
        
        elif "contributing" in task_lower or "contribuir" in task_lower:
            project = context.get("project", "Mi Proyecto")
            result = await self.generate_contributing(project)
            return f"🤝 **Guía de Contribución:**\n```markdown\n{result}\n```"
        
        elif "changelog" in task_lower:
            version = context.get("version", "1.0.0")
            changes = context.get("changes", [{"type": "added", "description": "Funcionalidad inicial"}])
            result = await self.generate_changelog(version, changes)
            return f"📋 **Changelog generado:**\n```markdown\n{result}\n```"
        
        else:
            return """📝 **Agente Documentador (DocWriter)**
Puedo ayudarte con:
- **Docstrings:** "Genera docstrings para este código: [código]"
- **README:** "Crea un README para mi proyecto Python"
- **API Docs:** "Documenta estos endpoints: [lista]"
- **Changelog:** "Genera changelog para v1.0"
¿Qué documentación necesitas hoy?"""