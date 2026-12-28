# main.py
import sys
from pathlib import Path
from contextlib import asynccontextmanager
import locale
import re

sys.path.append(str(Path(__file__).parent))
sys.path.append(str(Path(__file__).parent / "static"))

from fastapi import FastAPI, WebSocket, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from core.orchestrator import Orchestrator
from core.auth import get_db, get_current_user
from core.websocket_manager import ConnectionManager
from core.armytage_agent import ArmytageAgent
from core.agent_bus import bus
from core.autonomous_workflow import AutonomousWorkflow
import uvicorn
import json
import logging
import asyncio

# === SOLUCIÓN PARA ERROR DE CODIFICACIÓN EN WINDOWS ===
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ws_manager = None
orch = None
armytage = None
workflow = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ws_manager, orch, armytage, workflow
    ws_manager = ConnectionManager()
    orch = Orchestrator(ws_manager=ws_manager)
    logger.info("Orquestador inicializado")
    
    # Inicializar workflow autónomo y registrarlo en el orquestador
    workflow = AutonomousWorkflow(orch)
    orch.workflow = workflow
    logger.info("Workflow autónomo inicializado")
    
    armytage = ArmytageAgent(Path(__file__).parent, ws_manager, orch)
    loop = asyncio.get_running_loop()
    armytage.set_loop(loop)
    logger.info("Armytage creado y configurado")
    
    # Iniciar el bus de comunicación
    bus.start()
    
    yield
    
    if armytage:
        armytage.stop()
    bus.stop()
    logger.info("Apagando AgentMi")


app = FastAPI(title="AgentMi", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Archivos estáticos
app.mount("/static", StaticFiles(directory="static"), name="static")

# ==================== RUTA ESPECIAL PARA MONACO EDITOR LOCAL ====================
@app.get("/static/monaco/min/vs/{path:path}")
async def serve_monaco(path: str):
    """Sirve archivos de Monaco Editor con el tipo MIME correcto"""
    file_path = Path(f"static/monaco/min/vs/{path}")
    if not file_path.exists():
        raise HTTPException(status_code=404)
    
    if file_path.suffix == '.js':
        return FileResponse(file_path, media_type='application/javascript')
    elif file_path.suffix == '.map':
        return FileResponse(file_path, media_type='application/json')
    elif file_path.suffix == '.css':
        return FileResponse(file_path, media_type='text/css')
    elif file_path.suffix == '.html':
        return FileResponse(file_path, media_type='text/html')
    else:
        return FileResponse(file_path)


# ==================== RUTAS DE AUTENTICACIÓN ====================
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    login_path = Path("static/login/templates/login.html")
    if login_path.exists():
        return HTMLResponse(content=login_path.read_text(encoding='utf-8'))
    return HTMLResponse("<h1>Bienvenido a AgentMi</h1>")


@app.post("/api/auth/login")
async def login(request: Request):
    data = await request.json()
    username = data.get("username")
    password = data.get("password")
    db = get_db()
    success, user_data, token = db.authenticate(username, password)
    if success:
        return JSONResponse({"success": True, "token": token, "user": user_data})
    else:
        return JSONResponse({"success": False, "error": user_data or "Credenciales inválidas"}, status_code=400)


@app.post("/api/auth/register")
async def register(request: Request):
    data = await request.json()
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")
    db = get_db()
    success, message = db.create_user(username, password, email)
    if success:
        return JSONResponse({"success": True, "message": message})
    else:
        return JSONResponse({"success": False, "error": message}, status_code=400)


@app.get("/api/auth/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    return JSONResponse({"success": True, "user": current_user})


@app.get("/chat", response_class=HTMLResponse)
async def chat_interface(request: Request):
    chat_path = Path("static/templates/index.html")
    if chat_path.exists():
        return HTMLResponse(content=chat_path.read_text(encoding='utf-8'))
    return HTMLResponse("<h1>Error 404: Interfaz no encontrada.</h1>")


@app.get("/code-editor", response_class=HTMLResponse)
async def code_editor_page():
    editor_path = Path("CodeEditor/index.html")
    if editor_path.exists():
        return HTMLResponse(content=editor_path.read_text(encoding='utf-8'))
    return HTMLResponse("<h1>Error 404: CodeEditor no encontrado</h1>")


# ==================== ENDPOINTS DE UTILIDAD ====================
@app.post("/api/execute")
async def execute_code_endpoint(request: Request, current_user: dict = Depends(get_current_user)):
    from tools.code_executor import get_code_executor
    data = await request.json()
    code = data.get("code", "")
    if not code:
        return JSONResponse({"success": False, "output": "No se proporcionó código."})
    executor = get_code_executor()
    result = executor.execute(code)
    return JSONResponse(result)


@app.get("/api/kb/stats")
async def kb_stats(current_user: dict = Depends(get_current_user)):
    try:
        from tools.hybrid_knowledge import get_hybrid_knowledge_base
        kb = get_hybrid_knowledge_base()
        return JSONResponse({
            "docs": len(kb.documents) if hasattr(kb, 'documents') else 0,
            "chunks": len(kb.documents) if hasattr(kb, 'documents') else 0,
            "ready": kb.ready if hasattr(kb, 'ready') else False
        })
    except Exception as e:
        return JSONResponse({"docs": 0, "chunks": 0, "error": str(e)})


# ==================== ENDPOINTS DEL EDITOR DE CÓDIGO ====================
from core.code_agent import get_code_agent

@app.post("/api/code/analyze")
async def analyze_code_endpoint(request: Request, current_user: dict = Depends(get_current_user)):
    """Análisis rápido de código en tiempo real"""
    data = await request.json()
    code = data.get("code", "")
    language = data.get("language", "python")
    
    agent = get_code_agent()
    syntax_diagnostics = agent.analyze_syntax(code, language)
    common_mistakes = agent.analyze_for_common_mistakes(code, language)
    all_diagnostics = syntax_diagnostics + common_mistakes
    
    return JSONResponse({"diagnostics": all_diagnostics, "suggestions": []})

@app.post("/api/code/analyze-deep")
async def analyze_code_deep_endpoint(request: Request, current_user: dict = Depends(get_current_user)):
    try:
        data = await request.json()
        code = data.get("code", "")
        language = data.get("language", "python")
        
        agent = get_code_agent()
        syntax_diagnostics = agent.analyze_syntax(code, language)
        common_mistakes = agent.analyze_for_common_mistakes(code, language)
        all_diagnostics = syntax_diagnostics + common_mistakes
        
        # Llama a la versión async
        llm_suggestions = await agent.analyze_with_llm(code, language)
        
        return JSONResponse({
            "diagnostics": all_diagnostics,
            "suggestions": llm_suggestions
        })
    except Exception as e:
        logger.error(f"Error en endpoint analyze-deep: {e}")
        return JSONResponse({
            "diagnostics": [],
            "suggestions": [{
                "title": "Error del servidor",
                "description": str(e)[:100],
                "code": "",
                "severity": "error"
            }]
        }, status_code=500)

@app.post("/api/code/contextual-suggest")
async def contextual_suggest_endpoint(request: Request, current_user: dict = Depends(get_current_user)):
    data = await request.json()
    code = data.get("code", "")
    language = data.get("language", "python")
    
    agent = get_code_agent()
    suggestions = agent.get_contextual_suggestions(code, language)
    return JSONResponse({"suggestions": suggestions})

@app.post("/api/code/execute")
async def execute_code_editor_endpoint(request: Request, current_user: dict = Depends(get_current_user)):
    from tools.code_executor import get_code_executor
    data = await request.json()
    code = data.get("code", "")
    language = data.get("language", "python")
    
    if language != "python":
        return JSONResponse({"output": f"⚠️ Ejecución solo soportada para Python. Lenguaje: {language}"})
    
    executor = get_code_executor()
    result = executor.execute(code)
    return JSONResponse({"output": result.get("output", ""), "error": result.get("error")})


# ==================== WEBSOCKET ====================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = None):
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    try:
        from core.auth import jwt, SECRET_KEY, ALGORITHM
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            await websocket.close(code=4001, reason="Invalid token")
            return
    except Exception as e:
        logger.error(f"Auth error: {e}")
        await websocket.close(code=4001, reason="Invalid token")
        return

    await ws_manager.connect(websocket, username)
    await ws_manager.send_personal_message({
        "agent": "System",
        "response": f"Conectado como {username}"
    }, username)

    try:
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_text("pong")
                    continue
                if orch:
                    resp = orch.route(data, user_id=username)
                    await ws_manager.send_personal_message(resp, username)
                else:
                    await ws_manager.send_personal_message({
                        "agent": "System",
                        "response": "Orquestador no disponible"
                    }, username)
            except asyncio.TimeoutError:
                try:
                    await websocket.send_text("ping")
                except:
                    break
                continue
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
    except Exception as e:
        logger.error(f"WebSocket general error: {e}")
    finally:
        ws_manager.disconnect(websocket, username)


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)