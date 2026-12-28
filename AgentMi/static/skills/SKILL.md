---
name: orquestacion-estrategica
description: Úsala cuando el usuario pida un objetivo complejo que requiera múltiples pasos o la colaboración de varios agentes especializados.
allowed-tools: Read, Bash (para lanzar otros agentes)
---
# Protocolo de Orquestación Estratégica (CEO)

## Cuándo Usar
Cuando una tarea no puede ser completada por una sola habilidad y requiere dividir el problema en sub-tareas.

## Cuándo NO Usar
Para preguntas simples ("¿Qué hora es?") o tareas que una sola skill puede manejar directamente.

## Workflow
1.  **Análisis**: Divide el objetivo principal del usuario en una lista de tareas atómicas.
2.  **Delegación**: Para cada tarea, selecciona el agente/skill más adecuado. Ejecuta 'orquestador ejecutar [tarea]'.
3.  **Síntesis**: Recopila los resultados de todas las tareas.
4.  **Entrega**: Presenta un informe unificado al usuario, citando las fuentes de cada sub-agente.