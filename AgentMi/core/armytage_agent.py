# core/armytage_agent.py
import asyncio
import logging
import random
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Set

from watchdog.events import FileSystemEventHandler, FileModifiedEvent
from watchdog.observers.polling import PollingObserver

from tools.local_llm import get_gemma_llm
from core.websocket_manager import ConnectionManager

logger = logging.getLogger(__name__)

class ArmytageAgent(FileSystemEventHandler):
    def __init__(self, project_root: Path, ws_manager: ConnectionManager, orchestrator):
        super().__init__()
        self.project_root = project_root.resolve()
        self.ws_manager = ws_manager
        self.orchestrator = orchestrator
        self.loop = None
        self.broadcast_ready = False
        self.llm = None
        self.is_running = True

        # Solo vigilar la carpeta Project/
        self.watch_dir = self.project_root / "Project"
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Armytage vigilará: {self.watch_dir}")

        try:
            self.llm = get_gemma_llm()
        except Exception as e:
            logger.error(f"LLM error: {e}")

        self.extensions = {'.py', '.js', '.html', '.css', '.md', '.txt', '.json'}
        self.exclude_dirs = {'__pycache__', '.git', '.venv'}
        self.last_activity: Dict[Path, float] = {}
        self.cooldown_seconds = 30

        self.observer = PollingObserver(timeout=1.0)
        self.observer.schedule(self, str(self.watch_dir), recursive=True)
        self.observer.start()
        logger.info(f"Armytage OK")

        self.auto_thread = threading.Thread(target=self._periodic_improvement, daemon=True)
        self.auto_thread.start()

    def set_loop(self, loop):
        self.loop = loop
        self.broadcast_ready = True
        self._broadcast("🤖 Armytage activo, vigilando carpeta Project/.")

    def dispatch(self, event):
        if not self.is_running or not isinstance(event, FileModifiedEvent):
            return
        path = Path(event.src_path)
        if self.watch_dir in path.parents or path.parent == self.watch_dir:
            if path.suffix in self.extensions and not any(excl in path.parts for excl in self.exclude_dirs):
                if time.time() - self.last_activity.get(path, 0) > self.cooldown_seconds:
                    self.last_activity[path] = time.time()
                    threading.Thread(target=self._analyze_file, args=(path,), daemon=True).start()

    def _analyze_file(self, file_path: Path):
        self._broadcast_progress(f"Analizando: {file_path.relative_to(self.watch_dir)}")
        # Aquí puedes integrar el análisis real con LLM si lo deseas
        self._broadcast(f"🔍 {file_path.name} analizado.")
        self._broadcast_progress("En espera...")

    def _periodic_improvement(self):
        while self.is_running:
            time.sleep(300)
            py_files = list(self.watch_dir.rglob("*.py"))
            if py_files:
                chosen = random.choice(py_files)
                self._broadcast_progress(f"🔄 Revisión: {chosen.relative_to(self.watch_dir)}")
                self._analyze_file(chosen)

    def _broadcast(self, msg: str):
        if self.ws_manager and self.loop and self.broadcast_ready:
            asyncio.run_coroutine_threadsafe(self.ws_manager.broadcast({"type":"agent_message","agent":"Armytage","response":msg}), self.loop)

    def _broadcast_progress(self, status: str):
        if self.ws_manager and self.loop and self.broadcast_ready:
            asyncio.run_coroutine_threadsafe(self.ws_manager.broadcast({"type":"armytage_progress","status":status}), self.loop)

    def stop(self):
        self.is_running = False
        self.observer.stop()
        self.observer.join()