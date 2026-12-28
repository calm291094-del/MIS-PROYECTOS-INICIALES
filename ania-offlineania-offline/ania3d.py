#!/usr/bin/env python3
"""
Ania Desktop 3D - Avatar GLB real con PyQt5 + WebEngine
Sin Edge, sin Firefox, offline después de instalar PyQt5/PyQtWebEngine.
"""

import os
import sys
import time
import subprocess
import urllib.request

# Intentar mejorar compatibilidad WebGL en equipos antiguos
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS",
    "--enable-webgl --ignore-gpu-blocklist"
)

# ========== RUTAS ==========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
AVATAR_DIR = os.path.join(BASE_DIR, "avatar")
SERVER_SCRIPT = os.path.join(BASE_DIR, "ania_server.py")
DESKTOP_HTML = os.path.join(STATIC_DIR, "desktop_avatar.html")

server_process = None
own_server = False


# ========== HTML 3D OFFLINE ==========
HTML = r'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Ania 3D</title>
<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  user-select: none;
}

html, body {
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: transparent;
  font-family: "Segoe UI", system-ui, sans-serif;
  color: #e5e7eb;
}

#view {
  position: absolute;
  inset: 0;
}

canvas {
  outline: none;
}

#hud {
  position: absolute;
  left: 50%;
  bottom: 12px;
  transform: translateX(-50%);
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  background: rgba(15, 23, 42, 0.55);
  border: 1px solid rgba(34, 211, 238, 0.35);
  z-index: 10;
  white-space: nowrap;
}

#holo {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  z-index: 2;
  pointer-events: none;
}

#core {
  width: 110px;
  height: 110px;
  border-radius: 50%;
  background: radial-gradient(
    circle at 30% 30%,
    #ffffff,
    #22d3ee 35%,
    #7c3aed 75%
  );
  box-shadow:
    0 0 40px rgba(34, 211, 238, 0.75),
    0 0 90px rgba(124, 58, 237, 0.45);
  animation: pulse 2.4s ease-in-out infinite;
}

#msg {
  position: absolute;
  bottom: 52px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 11px;
  white-space: nowrap;
}

#error {
  position: absolute;
  top: 12px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.5);
  color: #fecaca;
  padding: 6px 10px;
  border-radius: 8px;
  font-size: 11px;
  z-index: 20;
  max-width: 90%;
  text-align: center;
}

.hidden {
  display: none !important;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.07); }
}
</style>
</head>
<body>

<div id="view"></div>

<div id="holo">
  <div id="core"></div>
  <div id="msg">Iniciando Ania 3D...</div>
</div>

<div id="error" class="hidden"></div>
<div id="hud">ANIA 3D</div>

<script>
const state = {
  ready: false,
  model: null,
  mixer: null,
  clock: null,
  scene: null,
  camera: null,
  renderer: null,
  baseY: 0,
  avatar: ""
};

const holo = document.getElementById("holo");
const msg = document.getElementById("msg");
const hud = document.getElementById("hud");
const errorBox = document.getElementById("error");

function showError(t) {
  errorBox.textContent = t;
  errorBox.classList.remove("hidden");
}

function setHud(t) {
  hud.textContent = t;
}

function showHolo(t) {
  holo.classList.remove("hidden");
  msg.textContent = t;
}

function hideHolo() {
  holo.classList.add("hidden");
}

function getHash() {
  try {
    return decodeURIComponent((location.hash || "").replace(/^#/, "").trim());
  } catch (e) {
    return "";
  }
}

async function loadThreeOffline() {
  return new Promise(resolve => {
    const a = document.createElement("script");
    a.src = "/static/js/three.min.js";

    a.onload = () => {
      const b = document.createElement("script");
      b.src = "/static/js/GLTFLoader.js";

      b.onload = () => resolve(!!(window.THREE && window.THREE.GLTFLoader));
      b.onerror = () => resolve(false);

      document.head.appendChild(b);
    };

    a.onerror = () => resolve(false);
    document.head.appendChild(a);
  });
}

function initThree() {
  if (!window.THREE) throw new Error("THREE no cargado");

  state.scene = new THREE.Scene();

  state.camera = new THREE.PerspectiveCamera(
    38,
    innerWidth / innerHeight,
    0.1,
    100
  );

  state.camera.position.set(0, 1.05, 2.7);
  state.camera.lookAt(0, 0.9, 0);

  state.renderer = new THREE.WebGLRenderer({
    alpha: true,
    antialias: true
  });

  state.renderer.setClearColor(0x000000, 0);
  state.renderer.setSize(innerWidth, innerHeight);
  state.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));

  document.getElementById("view").appendChild(state.renderer.domElement);

  state.scene.add(new THREE.HemisphereLight(0xffffff, 0x111827, 1.3));

  const key = new THREE.DirectionalLight(0xffffff, 1.1);
  key.position.set(2, 4, 3);
  state.scene.add(key);

  const cyan = new THREE.PointLight(0x22d3ee, 1.6, 10);
  cyan.position.set(-2, 1.5, -1);
  state.scene.add(cyan);

  const purple = new THREE.PointLight(0x7c3aed, 1.4, 12);
  purple.position.set(2, 1, -1.5);
  state.scene.add(purple);

  state.clock = new THREE.Clock();

  animate();

  addEventListener("resize", () => {
    state.camera.aspect = innerWidth / innerHeight;
    state.camera.updateProjectionMatrix();
    state.renderer.setSize(innerWidth, innerHeight);
  });
}

function animate() {
  requestAnimationFrame(animate);

  if (!state.renderer) return;

  const dt = state.clock.getDelta();
  const t = state.clock.elapsedTime;

  if (state.model) {
    state.model.rotation.y = t * 0.18 + Math.sin(t * 0.4) * 0.15;
    state.model.position.y = state.baseY + Math.sin(t * 1.4) * 0.03;
  }

  if (state.mixer) {
    state.mixer.update(dt);
  }

  state.renderer.render(state.scene, state.camera);
}

function clearModel() {
  if (state.model && state.scene) {
    state.scene.remove(state.model);
  }

  state.model = null;
  state.mixer = null;
}

function frame(obj) {
  const box = new THREE.Box3().setFromObject(obj);
  const size = box.getSize(new THREE.Vector3());
  const max = Math.max(size.x, size.y, size.z) || 1;

  obj.scale.setScalar(1.75 / max);

  const b = new THREE.Box3().setFromObject(obj);
  const c = b.getCenter(new THREE.Vector3());
  const s = b.getSize(new THREE.Vector3());

  obj.position.sub(c);
  obj.position.y += s.y / 2;

  state.baseY = obj.position.y + 0.02;
}

async function loadAvatar(path) {
  state.avatar = path;

  if (!path) {
    showHolo("Sin avatar");
    setHud("ANIA 3D • sin avatar");
    return;
  }

  setHud("ANIA 3D • cargando");

  if (!state.ready) {
    showHolo("Cargando Three.js...");

    const ok = await loadThreeOffline();

    if (!ok) {
      showError("No se pudo cargar /static/js/three.min.js o /static/js/GLTFLoader.js");
      showHolo("Sin motor 3D");
      setHud("ANIA 3D • error");
      return;
    }

    state.ready = true;

    try {
      initThree();
    } catch (e) {
      showError("WebGL no disponible: " + e.message);
      showHolo("Sin WebGL");
      setHud("ANIA 3D • error");
      return;
    }
  }

  clearModel();
  showHolo("Cargando " + path.split("/").pop());

  const loader = new THREE.GLTFLoader();
  const url = "/avatar/" + encodeURI(path);

  loader.load(
    url,
    (gltf) => {
      state.model = gltf.scene;
      frame(state.model);

      if (gltf.animations && gltf.animations.length) {
        state.mixer = new THREE.AnimationMixer(state.model);
        state.mixer.clipAction(gltf.animations[0]).play();
      }

      state.scene.add(state.model);
      hideHolo();
      setHud("ANIA 3D • activa");
    },
    (progress) => {
      if (progress.total > 0) {
        showHolo("Cargando... " + Math.round(progress.loaded / progress.total * 100) + "%");
      }
    },
    (err) => {
      console.error(err);
      showError("No se pudo cargar " + path);
      showHolo("Error avatar");
      setHud("ANIA 3D • error");
    }
  );
}

window.setAvatar = function(path) {
  if (!path) return;

  path = String(path).replace(/^#/, "");
  location.hash = path;
  loadAvatar(path);
};

addEventListener("hashchange", () => {
  const p = getHash();

  if (p && p !== state.avatar) {
    loadAvatar(p);
  }
});

loadAvatar(getHash() || "ania.glb");
</script>
</body>
</html>
'''


# ========== UTILIDADES ==========
def log(msg):
    print(f"[ANIA] {msg}")


def ensure_html():
    os.makedirs(STATIC_DIR, exist_ok=True)
    os.makedirs(AVATAR_DIR, exist_ok=True)

    with open(DESKTOP_HTML, "w", encoding="utf-8") as f:
        f.write(HTML)

    log(f"HTML creado/actualizado: {DESKTOP_HTML}")


def scan_avatar():
    avatars = []

    if os.path.isdir(AVATAR_DIR):
        for root, _, files in os.walk(AVATAR_DIR):
            for file in files:
                if file.lower().endswith(".glb"):
                    rel = os.path.relpath(
                        os.path.join(root, file),
                        AVATAR_DIR
                    ).replace("\\", "/")
                    avatars.append(rel)

    if "ania.glb" in avatars:
        return "ania.glb"

    return avatars[0] if avatars else "ania.glb"


# ========== SERVIDOR ==========
def server_ready():
    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:8080/api/status",
            timeout=0.7
        ) as r:
            return r.getcode() == 200
    except Exception:
        return False


def start_server():
    global server_process, own_server

    if server_ready():
        log("Servidor ya activo")
        return True

    if not os.path.isfile(SERVER_SCRIPT):
        log("No existe ania_server.py")
        return False

    log("Iniciando servidor...")

    kwargs = {
        "cwd": BASE_DIR,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "stdin": subprocess.DEVNULL,
    }

    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    server_process = subprocess.Popen(
        [sys.executable, SERVER_SCRIPT],
        **kwargs
    )

    own_server = True

    for _ in range(50):
        if server_ready():
            log("Servidor listo")
            return True

        if server_process.poll() is not None:
            break

        time.sleep(0.4)

    log("Servidor no respondió")
    return False


def stop_server():
    global server_process

    if server_process and own_server:
        try:
            server_process.terminate()
            server_process.wait(timeout=3)
        except Exception:
            pass

    server_process = None


# ========== VENTANA 3D ==========
def main():
    try:
        from PyQt5.QtCore import Qt, QUrl
        from PyQt5.QtGui import QColor
        from PyQt5.QtWidgets import (
            QApplication,
            QWidget,
            QVBoxLayout,
            QHBoxLayout,
            QLabel,
            QPushButton
        )
        from PyQt5.QtWebEngineWidgets import (
            QWebEngineView,
            QWebEnginePage,
            QWebEngineSettings
        )
    except Exception as e:
        log("Falta PyQt5 o PyQtWebEngine")
        log(f"Error: {e}")
        log("")
        log("Instala con:")
        log("python -m pip install PyQt5 PyQtWebEngine")
        return

    ensure_html()

    avatar = scan_avatar()
    log(f"Avatar seleccionado: {avatar}")

    start_server()

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    class TitleBar(QWidget):
        def __init__(self, window):
            super().__init__()

            self.window_ref = window
            self._drag = None

            self.setFixedHeight(30)
            self.setStyleSheet("""
                background-color: rgba(15, 23, 42, 200);
                border-bottom: 1px solid rgba(34, 211, 238, 90);
            """)

            layout = QHBoxLayout(self)
            layout.setContentsMargins(8, 0, 8, 0)
            layout.setSpacing(6)

            dot = QLabel("●")
            dot.setStyleSheet("color: #22d3ee; font-size: 10px;")

            title = QLabel("ANIA 3D")
            title.setStyleSheet("color: #e5e7eb; font-size: 12px;")

            close_btn = QPushButton("✕")
            close_btn.setFixedSize(28, 20)
            close_btn.setCursor(Qt.PointingHandCursor)
            close_btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #e5e7eb;
                    border: none;
                    border-radius: 6px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background: rgba(239, 68, 68, 90);
                }
            """)
            close_btn.clicked.connect(window.close)

            layout.addWidget(dot)
            layout.addWidget(title)
            layout.addStretch(1)
            layout.addWidget(close_btn)

        def mousePressEvent(self, event):
            if event.button() == Qt.LeftButton:
                self._drag = event.globalPos() - self.window_ref.frameGeometry().topLeft()
                event.accept()

        def mouseMoveEvent(self, event):
            if self._drag is not None and event.buttons() & Qt.LeftButton:
                self.window_ref.move(event.globalPos() - self._drag)
                event.accept()

        def mouseReleaseEvent(self, event):
            self._drag = None

    class MainWindow(QWidget):
        def __init__(self, url):
            super().__init__()

            self.setWindowFlags(
                Qt.FramelessWindowHint |
                Qt.WindowStaysOnTopHint |
                Qt.Tool
            )

            self.setAttribute(Qt.WA_TranslucentBackground, True)

            self.resize(430, 560)
            self.move(120, 80)

            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)

            self.titlebar = TitleBar(self)
            layout.addWidget(self.titlebar)

            self.view = QWebEngineView()

            self.page = QWebEnginePage(self)

            try:
                self.page.setBackgroundColor(QColor(0, 0, 0, 0))
            except Exception:
                pass

            self.view.setPage(self.page)

            settings = self.view.settings()

            for name in [
                "WebGLEnabled",
                "WebGLSupportEnabled",
                "JavascriptEnabled",
                "LocalStorageEnabled",
                "Accelerated2dCanvasEnabled",
                "LocalContentCanAccessRemoteUrls"
            ]:
                attr = getattr(QWebEngineSettings, name, None)
                if attr is not None:
                    try:
                        settings.setAttribute(attr, True)
                    except Exception:
                        pass

            self.view.setStyleSheet("background: transparent;")

            layout.addWidget(self.view)

            self.view.load(QUrl(url))

        def closeEvent(self, event):
            stop_server()
            event.accept()

    url = f"http://127.0.0.1:8080/static/desktop_avatar.html#{avatar}"
    log(f"Abriendo: {url}")

    win = MainWindow(url)
    win.show()

    log("Ventana abierta")
    log("Arrastra desde la barra superior")
    log("Cierra con el botón X")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()