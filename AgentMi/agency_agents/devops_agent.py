# AgentTrabajadores/devops_agent.py
"""
Agente DevOps / Infraestructura
Automatiza despliegues, monitoreo, CI/CD
"""
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

class DevOpsEngineer:
    """
    Agente especializado en DevOps
    Capacidades:
    - Generación de Dockerfiles
    - Configuración de CI/CD (GitHub Actions, GitLab CI)
    - Scripts de despliegue
    - Monitoreo y alertas
    - Backup y recuperación
    """
    def __init__(self, name: str = "DevOps"):
        self.name = name
        self.role = "DevOps Engineer Senior"
        self.deployment_history = []

    async def generate_dockerfile(self, language: str = "python", port: int = 8000) -> str:
        if language.lower() == "python":
            dockerfile = f'''# Dockerfile optimizado para Python
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app /app
EXPOSE {port}
CMD ["python", "main.py"]
'''
        else:
            dockerfile = f'# Dockerfile base for {language}\nFROM alpine:latest\nCMD ["sh"]'
        return dockerfile

    async def generate_github_actions(self, project_name: str, python_version: str = "3.11") -> str:
        # NOTA: Se usaron dobles llaves {{ }} para escapar el formato de GitHub Actions en f-strings
        workflow = f'''name: CI/CD Pipeline
on:
  push:
    branches: [ main ]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: "{python_version}"
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest
      - name: Test with pytest
        run: pytest
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker
        run: docker build -t {project_name} .
'''
        return workflow

    async def generate_deploy_script(self, environment: str = "production") -> str:
        script = f'''#!/bin/bash
# Script de despliegue para {environment}
echo "🚀 Iniciando despliegue..."
docker-compose pull
docker-compose up -d --force-recreate
echo "✅ Despliegue completado"
'''
        return script

    async def generate_monitoring_config(self) -> str:
        return '''# prometheus.yml
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: 'app'
    static_configs:
      - targets: ['localhost:8000']
'''

class DevOpsAgent(DevOpsEngineer):
    """Wrapper para usar como agente normal en el sistema multiagente"""
    def __init__(self):
        super().__init__(name="DevOps")
        self.keywords = ["docker", "despliegue", "deploy", "ci/cd", "github actions", "monitoreo", "infraestructura"]

    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "dockerfile" in task_lower:
            lang = "python"
            if "node" in task_lower: lang = "node"
            result = await self.generate_dockerfile(lang)
            return f"🐳 **Dockerfile generado:**\n```dockerfile\n{result}\n```"
        
        elif "github" in task_lower or "actions" in task_lower:
            result = await self.generate_github_actions("mi-proyecto")
            return f"⚙️ **GitHub Actions Workflow:**\n```yaml\n{result}\n```"
        
        elif "despliegue" in task_lower or "deploy" in task_lower:
            result = await self.generate_deploy_script()
            return f"🚀 **Script de Despliegue:**\n```bash\n{result}\n```"
        
        elif "monitoreo" in task_lower:
            result = await self.generate_monitoring_config()
            return f"📊 **Config Prometheus:**\n```yaml\n{result}\n```"
        
        else:
            return """🛠️ **Agente DevOps**
Puedo generar:
- 🐳 **Dockerfiles:** "Crea un Dockerfile para Python"
- ⚙️ **CI/CD:** "Genera GitHub Actions para mi proyecto"
- 🚀 **Deploy:** "Script de despliegue básico"
- 📊 **Monitoreo:** "Configuración básica de Prometheus"
¿Qué necesitas para tu infraestructura?"""