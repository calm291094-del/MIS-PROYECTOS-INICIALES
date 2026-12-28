🌟 Introducción

AgentMi es un asistente multiagente local que funciona completamente sin internet. Utiliza modelos de lenguaje GGUF (Qwen2.5-1.5B) para procesar consultas, analizar código y coordinar múltiples agentes especializados. El sistema está diseñado para desarrolladores que necesitan un asistente de IA potente y privado.

📁 Estructura de carpetas del proyecto

```
AgentMi/
├── agents/                          # Agentes especializados
│   ├── ania_agent.py               # Agente con personalidad anime
│   ├── base_agent.py               # Clase base para todos los agentes
│   ├── frontend_dev.py             # Experto en desarrollo frontend
│   ├── learner.py                  # Asistente general (agente por defecto)
│   ├── python_dev.py               # Experto en Python y Django
│   └── self_analyzer.py            # Auditor de código y seguridad
│
├── core/                           # Núcleo del sistema
│   ├── armytage_agent.py           # Agente autónomo que vigila el código
│   ├── armytage_learning.py        # Módulo de aprendizaje de Armytage
│   ├── auth.py                     # Autenticación de usuarios (JWT)
│   ├── orchestrator.py             # Orquestador central (enruta consultas)
│   └── websocket_manager.py        # Gestor de conexiones WebSocket
│
├── models/                         # Modelos de IA locales
│   └── llm/                        # Modelos GGUF (ej: qwen2.5-1.5b-instruct-q4_k_m.gguf)
│
├── static/                         # Archivos estáticos del frontend
│   ├── login/templates/            # Página de login
│   ├── knowledge_base/             # Documentación para búsqueda híbrida
│   └── templates/index.html        # Interfaz principal de chat
│
├── tools/                          # Herramientas del sistema
│   ├── code_analyzer.py            # Análisis estático de código (pylint, flake8)
│   ├── code_executor.py            # Sandbox seguro para ejecutar código Python
│   ├── hybrid_knowledge.py         # Base de conocimiento híbrida (semántica + BM25)
│   └── local_llm.py                # Motor de inferencia GGUF
│
├── data/armytage/                  # Memoria persistente de Armytage
├── main.py                         # Punto de entrada del servidor
├── config.py                       # Configuración del sistema
├── .env                            # Variables de entorno
└── requirements.txt                # Dependencias (opcional)
```

⚙️ Requerimientos del sistema

Componente Mínimo Recomendado
Sistema Operativo Windows 10 / Linux / macOS Windows 11 / Ubuntu 22.04
Python 3.8 o superior 3.10 o superior
RAM 4 GB 8 GB o más
Almacenamiento 4 GB libres 8 GB (para modelos más grandes)
Procesador Intel Core i3 / AMD Ryzen 3 Intel Core i5+ con soporte AVX2
GPU No requerida (funciona en CPU) NVIDIA GPU (para aceleración)

📦 Dependencias principales

Instala las dependencias con:

```bash
pip install fastapi uvicorn watchdog python-dotenv pyyaml
pip install llama-cpp-python sentence-transformers chromadb rank-bm25
```

🚀 Primeros pasos

1. Iniciar el servidor

```bash
python main.py
```

El servidor se iniciará en http://127.0.0.1:8000

2. Iniciar sesión

· Usuario: root
· Contraseña: 4815162342

(Puedes registrar nuevos usuarios desde la interfaz de login)

3. Interfaz de chat

Accede a http://127.0.0.1:8000/chat después de iniciar sesión.

🎮 Cómo aprovechar al máximo las funcionalidades

🤖 Comandos @ (mencionar agentes)

Comando Función Ejemplo
@ania Agente con personalidad anime @ania cuéntame un chiste
@python Experto en Python/Django @python escribe una función que lea un CSV
@frontend Experto en HTML/CSS/JS @frontend crea un botón con tailwind
@analyzer Auditor de código y seguridad @analyzer revisa este código: ...
@learner Asistente general (por defecto) @learner explica qué es FastAPI
@system Comandos del sistema @system hora o @system estado
@armytage Agente autónomo @armytage ¿qué archivos has analizado?

⚡ Comando !ejecutar

Ejecuta código Python de forma segura en el sandbox:

```
!ejecutar print("Hola mundo")
for i in range(5):
    print(f"Número: {i}")
```

🛠️ Panel de ejecutor de código

1. Haz clic en la pestaña "🛠️ Ejecutor"
2. Escribe o pega código Python
3. Presiona "▶ Ejecutar"
4. La salida aparecerá en el panel inferior

🤖 Armytage (agente autónomo)

Armytage vigila automáticamente los archivos de tu proyecto:

· Detección automática: Cuando guardas un archivo .py, Armytage lo analiza
· Revisión periódica: Cada 5 minutos analiza un archivo aleatorio
· Sugerencias: Propone mejoras de código, seguridad y rendimiento
· Logs en tiempo real: Su actividad aparece en el panel lateral "📋 Actividad"

📚 Base de conocimiento híbrida

El sistema indexa automáticamente los archivos en static/knowledge_base/:

· Búsqueda semántica: Encuentra información por significado
· Búsqueda por palabras clave: Localiza términos exactos
· Contexto enriquecido: Usa el conocimiento para responder preguntas

Para aprovecharla:

1. Coloca documentación (.txt, .md) en static/knowledge_base/
2. El sistema la indexará automáticamente al iniciar
3. Las preguntas relacionadas usarán este contexto

🔌 Atajos y tips

Acción Cómo hacerlo
Menú de comandos @ Haz clic en el botón @ ▼ junto al input
Autocompletado Escribe @ y aparecerán sugerencias
Limpiar chat Ve a Ajustes → "🧹 Limpiar historial visual"
Cerrar sesión Botón "🚪 Cerrar Sesión" en el sidebar
Sonidos/Notificaciones Activa/desactiva en Ajustes

🎯 Casos de uso avanzados

1. Revisión automática de código

Modifica cualquier archivo .py del proyecto. Armytage lo detectará y enviará sugerencias al chat.

2. Consultas con contexto

Pregunta sobre documentación que hayas colocado en knowledge_base/:

```
¿Cómo se usa la función read_csv en pandas?
```

3. Depuración con ejecutor

Pega código sospechoso en el panel Ejecutor para probarlo de forma segura.

4. Equipos de agentes (The Agency)

Si tienes la carpeta agency_agents/ con los 147 agentes, puedes usar:

```
@team listar
@team engineering "revisa el código de orchestrator.py"
@agent frontend-developer "crea un formulario de login"
```

🐛 Solución de problemas comunes

Problema Posible solución
WebSocket no conecta Verifica que el servidor esté corriendo y que el token sea válido
Modelo no carga Asegúrate de que el archivo .gguf esté en models/llm/
Error de codificación El código ya incluye la corrección UTF-8 para Windows
Armytage no analiza Verifica que los archivos no estén en la lista de exclusión
Respuestas en inglés El system prompt fuerza español, pero puedes preguntar "responde en español"

📊 Estadísticas y monitoreo

· Conexión WebSocket: Indicador en sidebar (● Conectado / ● Reconectando)
· Armytage: Estado en tiempo real en "🤖 Armytage" y "📋 Actividad"
· Base de conocimiento: Pestaña "📜 Knowledge" muestra documentos indexados

🔐 Seguridad

· Autenticación: JWT con tokens almacenados en localStorage
· Ejecución de código: Sandbox aislado con límites de tiempo/memoria
· WebSocket: Token requerido en cada conexión
· CORS: Configurado para aceptar solo orígenes específicos

📝 Notas finales

· El sistema está diseñado para funcionar completamente offline
· Puedes cambiar el modelo GGUF editando LLM_MODEL_PATH en .env
· Para mejor rendimiento, usa modelos Q4_K_M (equilibrio calidad/velocidad)
· Armytage excluye automáticamente archivos del sistema (main.py, armytage_agent.py, etc.)

---

¡Disfruta de AgentMi! 🚀