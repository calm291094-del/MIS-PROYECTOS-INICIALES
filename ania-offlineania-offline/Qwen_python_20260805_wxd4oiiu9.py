#!/usr/bin/env python3
"""
Ania 3D Pro v6 - Animaciones múltiples + Caminata en ventana
PyQt5 + WebEngine | 100% OFFLINE
"""
import os, sys, time, json, subprocess, urllib.request, threading
from datetime import datetime
from pathlib import Path

os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (
    "--enable-webgl --ignore-gpu-blocklist "
    "--disable-es3-apis --disable-es3-gl-context "
    "--use-angle=d3d11 --disable-gpu-sandbox"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
AVATAR_DIR = os.path.join(BASE_DIR, "avatar")
SERVER_SCRIPT = os.path.join(BASE_DIR, "ania_server.py")
DESKTOP_HTML = os.path.join(STATIC_DIR, "desktop_avatar.html")
PIPER_DIR = os.path.join(BASE_DIR, "piper_tts")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
VOSK_MODEL_DIR = os.path.join(BASE_DIR, "models", "es", "vosk-model-small-es-0.42")

PIPER_EXE = os.path.join(PIPER_DIR, "piper.exe")
PIPER_MODEL = None
if os.path.isdir(PIPER_DIR):
    for f in os.listdir(PIPER_DIR):
        if f.endswith(".onnx") and not f.endswith(".json"):
            PIPER_MODEL = os.path.join(PIPER_DIR, f)
            break

server_process = None
own_server = False
alarms = []
last_hour_announced = -1

# ========== HTML MEJORADO - ANIMACIONES MÚLTIPLES + CAMINATA ==========
HTML = r'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Ania 3D</title>
<style>
* { margin:0; padding:0; box-sizing:border-box; user-select:none; }
html, body {
  width:100%; height:100%; overflow:hidden;
  background:transparent;
  font-family:"Segoe UI", system-ui, sans-serif;
  color:#e5e7eb;
}
#view { position:absolute; inset:0; cursor:grab; }
#view:active { cursor:grabbing; }
canvas { outline:none; display:block; }

#hud {
  position:absolute; left:50%; bottom:6px; transform:translateX(-50%);
  padding:4px 10px; border-radius:999px; font-size:10px; font-weight:500;
  background:rgba(15,23,42,.6);
  border:1px solid rgba(34,211,238,.4);
  backdrop-filter:blur(10px);
  z-index:10; white-space:nowrap;
}

#holo {
  position:absolute; inset:0; display:grid; place-items:center;
  z-index:2; pointer-events:none;
}
#core {
  width:60px; height:60px; border-radius:50%;
  background:radial-gradient(circle at 30% 30%, #fff, #22d3ee 35%, #7c3aed 75%);
  box-shadow:0 0 30px rgba(34,211,238,.8), 0 0 60px rgba(124,58,237,.5);
  animation:pulse 2.2s ease-in-out infinite;
}
#msg {
  position:absolute; bottom:26px; left:50%; transform:translateX(-50%);
  font-size:9.5px; font-weight:500; white-space:nowrap;
  text-shadow:0 1px 4px rgba(0,0,0,.7);
}
#progress {
  position:absolute; bottom:18px; left:50%; transform:translateX(-50%);
  width:110px; height:2px;
  background:rgba(34,211,238,.2); border-radius:2px; overflow:hidden; display:none;
}
#progressBar {
  height:100%; width:0%;
  background:linear-gradient(90deg, #22d3ee, #7c3aed);
  transition:width .2s;
}

#error {
  position:absolute; top:6px; left:50%; transform:translateX(-50%);
  background:rgba(239,68,68,.25); border:1px solid rgba(239,68,68,.5);
  color:#fecaca; padding:4px 8px; border-radius:6px;
  font-size:9.5px; z-index:20; max-width:92%; text-align:center;
  backdrop-filter:blur(8px);
}

/* Animación actual indicator */
#animIndicator {
  position:absolute; top:8px; right:8px;
  padding:4px 8px; border-radius:6px;
  background:rgba(124,58,237,.2);
  border:1px solid rgba(124,58,237,.4);
  font-size:9px; font-weight:600; color:#c4b5fd;
  z-index:15; opacity:0;
  transition:opacity .3s;
}
#animIndicator.show { opacity:1; }

/* MENÚ TIPO SMARTPHONE */
#actionSheet {
  position:fixed; left:0; right:0; bottom:0;
  max-height:90%;
  background:rgba(15,23,42,.97);
  border-top:1px solid rgba(34,211,238,.3);
  border-radius:20px 20px 0 0;
  backdrop-filter:blur(24px);
  box-shadow:0 -20px 60px rgba(0,0,0,.6), 0 0 40px rgba(34,211,238,.15);
  z-index:1000;
  transform:translateY(100%);
  transition:transform .35s cubic-bezier(.4,0,.2,1);
  overflow-y:auto;
  scrollbar-width:thin; scrollbar-color:#22d3ee transparent;
}
#actionSheet::-webkit-scrollbar { width:4px; }
#actionSheet::-webkit-scrollbar-thumb { background:linear-gradient(#22d3ee,#7c3aed); border-radius:2px; }
#actionSheet.show { transform:translateY(0); }

.as-handle {
  width:40px; height:4px; border-radius:2px;
  background:rgba(148,163,184,.4);
  margin:8px auto 6px;
}

.as-header {
  padding:8px 16px 14px;
  display:flex; align-items:center; justify-content:space-between;
  border-bottom:1px solid rgba(34,211,238,.15);
}
.as-greeting { font-size:11px; color:#94a3b8; font-weight:500; }
.as-time {
  font-size:22px; font-weight:700;
  background:linear-gradient(135deg,#22d3ee,#c4b5fd);
  -webkit-background-clip:text;
  -webkit-text-fill-color:transparent;
  background-clip:text;
  letter-spacing:-.5px;
}
.as-date { font-size:10px; color:#94a3b8; text-transform:capitalize; letter-spacing:.5px; }
.as-close {
  width:26px; height:26px; border-radius:50%;
  background:rgba(148,163,184,.2); border:none; color:#e5e7eb;
  font-size:13px; cursor:pointer;
  display:flex; align-items:center; justify-content:center;
  transition:all .15s;
}
.as-close:hover { background:rgba(239,68,68,.3); color:#fca5a5; }

.as-quote {
  padding:10px 16px;
  background:linear-gradient(135deg,rgba(124,58,237,.12),rgba(34,211,238,.08));
  border-bottom:1px solid rgba(34,211,238,.1);
  font-size:10.5px; color:#cbd5e1; font-style:italic;
  line-height:1.5;
}
.as-quote-author { font-size:9px; color:#64748b; margin-top:3px; font-style:normal; }

.as-section { padding:12px 14px; border-bottom:1px solid rgba(148,163,184,.08); }
.as-section-title {
  font-size:9px; font-weight:700; text-transform:uppercase;
  letter-spacing:1.5px; color:#64748b; margin-bottom:8px;
  padding-left:2px;
}

.as-grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:8px; }
.as-app {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:8px 4px; border-radius:12px;
  cursor:pointer; transition:all .18s;
  background:rgba(30,41,59,.4);
  border:1px solid transparent;
}
.as-app:hover {
  background:rgba(34,211,238,.12);
  border-color:rgba(34,211,238,.3);
  transform:translateY(-2px);
}
.as-app:active { transform:scale(.95); }

.as-app-icon {
  width:38px; height:38px; border-radius:11px;
  display:flex; align-items:center; justify-content:center;
  font-size:18px;
  box-shadow:0 4px 10px rgba(0,0,0,.3);
  position:relative;
}
.as-app-icon.cyan { background:linear-gradient(135deg,#22d3ee,#0891b2); }
.as-app-icon.purple { background:linear-gradient(135deg,#a78bfa,#7c3aed); }
.as-app-icon.pink { background:linear-gradient(135deg,#f472b6,#db2777); }
.as-app-icon.orange { background:linear-gradient(135deg,#fb923c,#ea580c); }
.as-app-icon.green { background:linear-gradient(135deg,#4ade80,#16a34a); }
.as-app-icon.red { background:linear-gradient(135deg,#f87171,#dc2626); }
.as-app-icon.blue { background:linear-gradient(135deg,#60a5fa,#2563eb); }
.as-app-icon.yellow { background:linear-gradient(135deg,#fbbf24,#d97706); }
.as-app-icon.slate { background:linear-gradient(135deg,#64748b,#334155); }

.as-badge {
  position:absolute; top:-3px; right:-3px;
  background:#ef4444; color:#fff;
  font-size:8px; font-weight:700;
  min-width:14px; height:14px; border-radius:7px;
  display:flex; align-items:center; justify-content:center;
  padding:0 3px;
  box-shadow:0 2px 4px rgba(239,68,68,.5);
  border:1.5px solid rgba(15,23,42,.9);
}

.as-app-label {
  font-size:9.5px; color:#cbd5e1; font-weight:500;
  text-align:center; line-height:1.1;
  max-width:100%; overflow:hidden;
  text-overflow:ellipsis; white-space:nowrap;
}

.as-list { display:flex; flex-direction:column; background:rgba(30,41,59,.4); border-radius:12px; overflow:hidden; }
.as-list-item {
  padding:10px 14px;
  display:flex; align-items:center; gap:10px;
  cursor:pointer; transition:all .15s;
  border-bottom:1px solid rgba(148,163,184,.08);
  font-size:12px;
}
.as-list-item:last-child { border-bottom:none; }
.as-list-item:hover { background:rgba(34,211,238,.08); }
.as-list-item:active { background:rgba(34,211,238,.15); }
.as-list-icon {
  width:28px; height:28px; border-radius:7px;
  display:flex; align-items:center; justify-content:center;
  font-size:14px; flex-shrink:0;
}
.as-list-content { flex:1; min-width:0; }
.as-list-title { font-weight:500; color:#e5e7eb; }
.as-list-sub { font-size:10px; color:#64748b; margin-top:1px; }
.as-list-arrow { color:#64748b; font-size:11px; }

.as-modal {
  position:absolute; inset:0;
  background:rgba(15,23,42,.98);
  backdrop-filter:blur(20px);
  z-index:10;
  display:none; flex-direction:column;
  border-radius:20px 20px 0 0;
}
.as-modal.show { display:flex; animation:fadeSlideUp .25s ease; }
.as-modal-header {
  padding:12px 16px;
  display:flex; align-items:center; gap:10px;
  border-bottom:1px solid rgba(34,211,238,.15);
}
.as-modal-back {
  width:28px; height:28px; border-radius:50%;
  background:rgba(34,211,238,.15); border:none; color:#22d3ee;
  font-size:14px; cursor:pointer;
  display:flex; align-items:center; justify-content:center;
  transition:all .15s;
}
.as-modal-back:hover { background:rgba(34,211,238,.25); }
.as-modal-title { font-size:13px; font-weight:600; color:#e5e7eb; }
.as-modal-list {
  flex:1; overflow-y:auto; padding:8px 12px;
  scrollbar-width:thin; scrollbar-color:#22d3ee transparent;
}
.as-modal-list::-webkit-scrollbar { width:4px; }
.as-modal-list::-webkit-scrollbar-thumb { background:linear-gradient(#22d3ee,#7c3aed); border-radius:2px; }

.as-avatar-item {
  padding:10px 12px; margin-bottom:4px;
  border-radius:10px; cursor:pointer;
  display:flex; align-items:center; gap:10px;
  background:rgba(30,41,59,.4);
  border:1px solid transparent;
  transition:all .15s;
}
.as-avatar-item:hover {
  background:rgba(34,211,238,.1);
  border-color:rgba(34,211,238,.2);
}
.as-avatar-item.current {
  background:rgba(34,211,238,.15);
  border-color:rgba(34,211,238,.4);
}
.as-avatar-icon {
  width:32px; height:32px; border-radius:50%;
  background:linear-gradient(135deg,#22d3ee,#7c3aed);
  display:flex; align-items:center; justify-content:center;
  font-size:14px; flex-shrink:0;
}
.as-avatar-name {
  flex:1; font-size:12px; font-weight:500;
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
}
.as-avatar-current-badge {
  font-size:9px; padding:2px 6px; border-radius:8px;
  background:rgba(34,211,238,.25); color:#22d3ee;
  font-weight:600;
}
.as-avatar-empty {
  padding:30px; text-align:center; color:#64748b; font-size:11px;
}

#pomodoroPanel, #tasksPanel, #chat, #alarmPanel {
  position:absolute;
  background:rgba(15,23,42,.96);
  border-radius:14px; z-index:50;
  backdrop-filter:blur(18px);
  box-shadow:0 20px 50px rgba(0,0,0,.6);
  display:none; flex-direction:column;
  overflow:hidden;
}

#pomodoroPanel {
  left:8px; bottom:8px;
  width:min(240px, calc(100% - 16px));
  border:1px solid rgba(239,68,68,.4);
}
#pomodoroPanel.show { display:flex; animation:slideIn .25s cubic-bezier(.4,0,.2,1); }
.pomo-h {
  padding:10px 12px; background:rgba(239,68,68,.12);
  border-bottom:1px solid rgba(239,68,68,.25);
  display:flex; align-items:center; justify-content:space-between;
}
.pomo-t { font-size:11px; font-weight:600; color:#f87171; }
.pomo-x {
  width:20px; height:20px; border-radius:5px;
  background:transparent; border:none; color:#94a3b8;
  cursor:pointer; font-size:13px;
}
.pomo-x:hover { color:#f87171; }
.pomo-display { padding:16px; text-align:center; }
.pomo-time {
  font-size:36px; font-weight:700;
  font-variant-numeric:tabular-nums;
  background:linear-gradient(135deg,#f87171,#fbbf24);
  -webkit-background-clip:text;
  -webkit-text-fill-color:transparent;
  letter-spacing:-1px;
}
.pomo-status {
  font-size:10px; color:#94a3b8; margin-top:4px;
  text-transform:uppercase; letter-spacing:1px; font-weight:600;
}
.pomo-controls { display:flex; gap:6px; padding:0 12px 12px; }
.pomo-btn {
  flex:1; padding:7px; border-radius:8px;
  background:rgba(30,41,59,.6);
  border:1px solid rgba(148,163,184,.2);
  color:#e5e7eb; font-size:11px; font-weight:500;
  cursor:pointer; transition:all .15s;
}
.pomo-btn:hover { background:rgba(34,211,238,.15); border-color:rgba(34,211,238,.3); }
.pomo-btn.primary {
  background:linear-gradient(135deg,#ef4444,#dc2626);
  border:none; color:#fff;
}
.pomo-btn.primary:hover { transform:scale(1.03); }

#tasksPanel {
  right:8px; bottom:8px;
  width:min(260px, calc(100% - 16px));
  height:min(340px, calc(100% - 16px));
  border:1px solid rgba(34,211,238,.4);
}
#tasksPanel.show { display:flex; animation:slideIn .25s cubic-bezier(.4,0,.2,1); }
.tasks-h {
  padding:10px 12px; background:rgba(34,211,238,.1);
  border-bottom:1px solid rgba(34,211,238,.2);
  display:flex; align-items:center; justify-content:space-between;
}
.tasks-t { font-size:11px; font-weight:600; color:#22d3ee; }
.tasks-count {
  font-size:9px; padding:2px 7px; border-radius:8px;
  background:rgba(34,211,238,.2); color:#22d3ee; font-weight:600;
}
.tasks-x {
  width:20px; height:20px; border-radius:5px;
  background:transparent; border:none; color:#94a3b8;
  cursor:pointer; font-size:13px;
}
.tasks-x:hover { color:#f87171; }

.tasks-form {
  padding:8px; display:flex; gap:4px;
  border-bottom:1px solid rgba(148,163,184,.1);
}
.tasks-input {
  flex:1; background:rgba(30,41,59,.6);
  border:1px solid rgba(148,163,184,.2);
  border-radius:7px; padding:6px 9px;
  color:#e5e7eb; font-size:11px; outline:none;
  font-family:inherit;
}
.tasks-input:focus { border-color:#22d3ee; }
.tasks-add {
  padding:6px 10px; border-radius:7px;
  background:linear-gradient(135deg,#22d3ee,#7c3aed);
  border:none; color:#fff; font-size:12px; font-weight:600;
  cursor:pointer; transition:all .15s;
}
.tasks-add:hover { transform:scale(1.05); }

.tasks-list {
  flex:1; overflow-y:auto; padding:6px;
  scrollbar-width:thin; scrollbar-color:#22d3ee transparent;
}
.tasks-list::-webkit-scrollbar { width:4px; }
.tasks-list::-webkit-scrollbar-thumb { background:linear-gradient(#22d3ee,#7c3aed); border-radius:2px; }

.task-item {
  padding:7px 9px; margin-bottom:4px;
  border-radius:8px;
  background:rgba(30,41,59,.4);
  display:flex; align-items:center; gap:7px;
  transition:all .15s;
}
.task-item.done { opacity:.5; }
.task-item.done .task-text { text-decoration:line-through; color:#64748b; }
.task-check {
  width:16px; height:16px; border-radius:4px;
  background:transparent;
  border:1.5px solid rgba(148,163,184,.4);
  cursor:pointer; flex-shrink:0;
  display:flex; align-items:center; justify-content:center;
  font-size:10px; color:transparent;
  transition:all .15s;
}
.task-check.checked {
  background:linear-gradient(135deg,#22d3ee,#7c3aed);
  border-color:transparent;
  color:#fff;
}
.task-text {
  flex:1; font-size:11px; color:#e5e7eb;
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
}
.task-del {
  width:18px; height:18px; border-radius:4px;
  background:transparent; border:none; color:#64748b;
  cursor:pointer; font-size:11px; opacity:0;
  transition:all .15s;
}
.task-item:hover .task-del { opacity:1; }
.task-del:hover { background:rgba(239,68,68,.2); color:#f87171; }

.tasks-empty {
  padding:24px; text-align:center;
  color:#64748b; font-size:10.5px;
}

#chat {
  right:8px; bottom:8px;
  width:min(260px, calc(100% - 16px));
  height:min(320px, calc(100% - 16px));
  border:1px solid rgba(34,211,238,.45);
}
#chat.show { display:flex; animation:slideIn .25s cubic-bezier(.4,0,.2,1); }
.ch-h {
  padding:10px 12px; background:rgba(34,211,238,.12);
  border-bottom:1px solid rgba(34,211,238,.25);
  display:flex; align-items:center; justify-content:space-between;
}
.ch-t { font-size:11px; font-weight:600; color:#22d3ee; }
.ch-x {
  width:20px; height:20px; border-radius:5px;
  background:transparent; border:none; color:#94a3b8;
  cursor:pointer; font-size:13px;
}
.ch-x:hover { background:rgba(239,68,68,.2); color:#f87171; }

#chatMsgs {
  flex:1; overflow-y:auto; padding:8px;
  display:flex; flex-direction:column; gap:5px;
  scrollbar-width:thin; scrollbar-color:#22d3ee transparent;
}
#chatMsgs::-webkit-scrollbar { width:4px; }
#chatMsgs::-webkit-scrollbar-thumb { background:linear-gradient(#22d3ee,#7c3aed); border-radius:2px; }
.cm {
  padding:7px 10px; border-radius:10px;
  font-size:11px; line-height:1.45; max-width:88%;
  animation:msgIn .22s ease;
}
.cm.u { background:rgba(124,58,237,.28); border:1px solid rgba(124,58,237,.45); align-self:flex-end; }
.cm.a { background:rgba(34,211,238,.18); border:1px solid rgba(34,211,238,.35); align-self:flex-start; }
.cm .ml {
  font-size:8.5px; font-weight:700; text-transform:uppercase;
  letter-spacing:.9px; color:#22d3ee; margin-bottom:3px;
}
.cm.u .ml { color:#c4b5fd; }

.ch-iw {
  padding:8px 10px; border-top:1px solid rgba(34,211,238,.25);
  display:flex; gap:5px;
}
#chatIn {
  flex:1; background:rgba(15,23,42,.65);
  border:1px solid rgba(148,163,184,.35);
  border-radius:7px; padding:7px 10px;
  color:#e5e7eb; font-size:11px; font-family:inherit; outline:none;
}
#chatIn:focus { border-color:#22d3ee; }
#chatSend {
  width:30px; height:30px; border-radius:7px;
  background:linear-gradient(135deg,#22d3ee,#7c3aed);
  border:none; color:#fff; font-size:12px; cursor:pointer;
  display:flex; align-items:center; justify-content:center;
}
#chatSend:hover { transform:scale(1.08); }

#alarmPanel {
  left:8px; bottom:8px;
  width:min(240px, calc(100% - 16px));
  border:1px solid rgba(251,191,36,.4);
}
#alarmPanel.show { display:flex; animation:slideIn .25s cubic-bezier(.4,0,.2,1); }
.al-h {
  padding:10px 12px; background:rgba(251,191,36,.12);
  border-bottom:1px solid rgba(251,191,36,.25);
  display:flex; align-items:center; justify-content:space-between;
}
.al-t { font-size:11px; font-weight:600; color:#fbbf24; }
.al-x {
  width:20px; height:20px; border-radius:5px;
  background:transparent; border:none; color:#94a3b8;
  cursor:pointer; font-size:13px;
}
.al-x:hover { color:#f87171; }

.al-form { padding:8px; display:flex; gap:5px; flex-wrap:wrap; }
.al-form input {
  background:rgba(30,41,59,.6);
  border:1px solid rgba(148,163,184,.3);
  border-radius:6px; padding:5px 7px;
  color:#e5e7eb; font-size:10.5px; font-family:inherit; outline:none;
}
.al-form input:focus { border-color:#fbbf24; }
.al-form input[type="time"] { width:85px; }
.al-form input[type="text"] { flex:1; min-width:90px; }
.al-form button {
  padding:5px 10px; border-radius:6px;
  background:linear-gradient(135deg,#fbbf24,#d97706);
  border:none; color:#fff; font-size:10.5px; font-weight:600;
  cursor:pointer;
}

.al-list {
  flex:1; overflow-y:auto; padding:6px; max-height:180px;
}
.al-item {
  padding:6px 8px; border-radius:7px;
  background:rgba(251,191,36,.08);
  border:1px solid rgba(251,191,36,.2);
  display:flex; align-items:center; gap:7px;
  font-size:10.5px; margin-bottom:3px;
}
.al-time { font-weight:700; color:#fbbf24; font-size:11.5px; }
.al-msg { flex:1; color:#cbd5e1; }
.al-del {
  width:16px; height:16px; border-radius:4px;
  background:transparent; border:none; color:#94a3b8;
  cursor:pointer; font-size:10px;
}
.al-del:hover { color:#f87171; }

#toast {
  position:fixed; top:12px; left:50%;
  transform:translateX(-50%) translateY(-16px);
  background:rgba(15,23,42,.95);
  border:1px solid rgba(34,211,238,.5);
  color:#e5e7eb; padding:7px 14px; border-radius:9px;
  font-size:10.5px; font-weight:500; z-index:2000;
  backdrop-filter:blur(18px);
  box-shadow:0 10px 30px rgba(34,211,238,.3);
  opacity:0; pointer-events:none;
  transition:all .3s cubic-bezier(.4,0,.2,1);
}
#toast.show { opacity:1; transform:translateX(-50%) translateY(0); }

.hidden { display:none !important; }
@keyframes pulse { 0%,100%{transform:scale(1);opacity:1} 50%{transform:scale(1.08);opacity:.85} }
@keyframes slideIn { from{opacity:0;transform:translateY(16px) scale(.95)} to{opacity:1;transform:translateY(0) scale(1)} }
@keyframes fadeSlideUp { from{opacity:0;transform:translateY(12px)} to{opacity:1;transform:translateY(0)} }
@keyframes msgIn { from{opacity:0;transform:translateY(5px)} to{opacity:1;transform:translateY(0)} }
</style>
</head>
<body>
<div id="view"></div>

<div id="holo">
  <div id="core"></div>
  <div id="msg">Iniciando...</div>
  <div id="progress"><div id="progressBar"></div></div>
</div>

<div id="error" class="hidden"></div>
<div id="hud">ANIA 3D</div>
<div id="toast"></div>
<div id="animIndicator"></div>

<div id="actionSheet">
  <div class="as-handle"></div>
  
  <div class="as-header">
    <div>
      <div class="as-greeting" id="asGreeting">Buenos días</div>
      <div class="as-time" id="asTime">--:--</div>
      <div class="as-date" id="asDate">Cargando...</div>
    </div>
    <button class="as-close" onclick="hideMenu()">✕</button>
  </div>
  
  <div class="as-quote" id="asQuote">
    "El éxito es la suma de pequeños esfuerzos repetidos día tras día."
    <div class="as-quote-author">— Robert Collier</div>
  </div>
  
  <div class="as-section">
    <div class="as-section-title">⚡ Acceso Rápido</div>
    <div class="as-grid">
      <div class="as-app" onclick="openApp('browser')">
        <div class="as-app-icon cyan">🌐</div>
        <div class="as-app-label">Navegador</div>
      </div>
      <div class="as-app" onclick="openApp('calc')">
        <div class="as-app-icon purple">🧮</div>
        <div class="as-app-label">Calculadora</div>
      </div>
      <div class="as-app" onclick="openApp('notepad')">
        <div class="as-app-icon orange">📝</div>
        <div class="as-app-label">Notas</div>
      </div>
      <div class="as-app" onclick="openApp('explorer')">
        <div class="as-app-icon blue">📁</div>
        <div class="as-app-label">Archivos</div>
      </div>
    </div>
  </div>
  
  <div class="as-section">
    <div class="as-section-title">🎯 Productividad</div>
    <div class="as-grid">
      <div class="as-app" onclick="togglePomodoro()">
        <div class="as-app-icon red">🍅</div>
        <div class="as-app-label">Pomodoro</div>
      </div>
      <div class="as-app" onclick="toggleTasks()">
        <div class="as-app-icon green">
          ✅
          <span class="as-badge" id="tasksBadge" style="display:none">0</span>
        </div>
        <div class="as-app-label">Tareas</div>
      </div>
      <div class="as-app" onclick="toggleAlarms()">
        <div class="as-app-icon yellow">⏰</div>
        <div class="as-app-label">Alarmas</div>
      </div>
      <div class="as-app" onclick="toggleChat()">
        <div class="as-app-icon pink">💬</div>
        <div class="as-app-label">Chat</div>
      </div>
    </div>
  </div>
  
  <div class="as-section">
    <div class="as-section-title">👤 Personalización</div>
    <div class="as-list">
      <div class="as-list-item" onclick="showAvatarModal()">
        <div class="as-list-icon purple">👤</div>
        <div class="as-list-content">
          <div class="as-list-title">Cambiar Avatar</div>
          <div class="as-list-sub" id="currentAvatarName">ania.glb</div>
        </div>
        <div class="as-list-arrow">›</div>
      </div>
      <div class="as-list-item" onclick="menuAction('greet')">
        <div class="as-list-icon cyan">👋</div>
        <div class="as-list-content">
          <div class="as-list-title">Saludar</div>
          <div class="as-list-sub">Ania te saluda</div>
        </div>
        <div class="as-list-arrow">›</div>
      </div>
      <div class="as-list-item" onclick="menuAction('time')">
        <div class="as-list-icon orange">🕐</div>
        <div class="as-list-content">
          <div class="as-list-title">Decir la hora</div>
          <div class="as-list-sub">Voz en español</div>
        </div>
        <div class="as-list-arrow">›</div>
      </div>
      <div class="as-list-item" onclick="menuAction('speak')">
        <div class="as-list-icon pink">🔊</div>
        <div class="as-list-content">
          <div class="as-list-title">Leer mensaje</div>
          <div class="as-list-sub">Escribe y Ania lo lee</div>
        </div>
        <div class="as-list-arrow">›</div>
      </div>
      <div class="as-list-item" onclick="menuAction('folder')">
        <div class="as-list-icon slate">📂</div>
        <div class="as-list-content">
          <div class="as-list-title">Carpeta de avatares</div>
          <div class="as-list-sub">Abrir en explorador</div>
        </div>
        <div class="as-list-arrow">›</div>
      </div>
    </div>
  </div>
  
  <div class="as-modal" id="avatarModal">
    <div class="as-modal-header">
      <button class="as-modal-back" onclick="hideAvatarModal()">‹</button>
      <div class="as-modal-title">Seleccionar Avatar</div>
    </div>
    <div class="as-modal-list" id="avatarModalList"></div>
  </div>
</div>

<div id="pomodoroPanel">
  <div class="pomo-h">
    <div class="pomo-t">🍅 Pomodoro</div>
    <button class="pomo-x" onclick="togglePomodoro()">✕</button>
  </div>
  <div class="pomo-display">
    <div class="pomo-time" id="pomoTime">25:00</div>
    <div class="pomo-status" id="pomoStatus">Listo para enfocar</div>
  </div>
  <div class="pomo-controls">
    <button class="pomo-btn" onclick="pomoReset()">Reset</button>
    <button class="pomo-btn primary" id="pomoMainBtn" onclick="pomoToggle()">Iniciar</button>
    <button class="pomo-btn" onclick="pomoSkip()">Saltar</button>
  </div>
</div>

<div id="tasksPanel">
  <div class="tasks-h">
    <div style="display:flex; align-items:center; gap:8px;">
      <div class="tasks-t">✅ Mis Tareas</div>
      <div class="tasks-count" id="tasksCount">0</div>
    </div>
    <button class="tasks-x" onclick="toggleTasks()">✕</button>
  </div>
  <div class="tasks-form">
    <input type="text" class="tasks-input" id="taskInput" placeholder="Nueva tarea..." />
    <button class="tasks-add" onclick="addTask()">+</button>
  </div>
  <div class="tasks-list" id="tasksList"></div>
</div>

<div id="chat">
  <div class="ch-h">
    <div class="ch-t">💬 Chat con Ania</div>
    <button class="ch-x" onclick="toggleChat()">✕</button>
  </div>
  <div id="chatMsgs">
    <div class="cm a"><div class="ml">Ania</div>¡Hola! Soy Ania. ¿En qué te ayudo?</div>
  </div>
  <div class="ch-iw">
    <input id="chatIn" type="text" placeholder="Escribe..." />
    <button id="chatSend">➤</button>
  </div>
</div>

<div id="alarmPanel">
  <div class="al-h">
    <div class="al-t">⏰ Alarmas</div>
    <button class="al-x" onclick="toggleAlarms()">✕</button>
  </div>
  <div class="al-form">
    <input type="time" id="alarmTime" />
    <input type="text" id="alarmMsg" placeholder="Mensaje..." />
    <button onclick="addAlarm()">+</button>
  </div>
  <div class="al-list" id="alarmList"></div>
</div>

<script src="qrc:///qtwebchannel/qwebchannel.js"></script>

<script>
const S = {
  ready:false, model:null, mixer:null, clock:null,
  scene:null, camera:null, renderer:null,
  baseY:0, avatar:"", avatars:[],
  scale:1, baseScale:1,
  animations:[],  // TODAS las animaciones
  currentAnim:null,
  animQueue:[],  // Cola de animaciones pendientes
  isWalking:false,
  walkDirection:1,
  walkSpeed:0.02,
  walkBounds:{min:-1.5, max:1.5},
  fitToWindow:true
};

const $ = id => document.getElementById(id);
const holo=$("holo"), msg=$("msg"), hud=$("hud"), err=$("error"),
      prog=$("progress"), pbar=$("progressBar"), toast=$("toast"),
      actionSheet=$("actionSheet"), animIndicator=$("animIndicator");

function showErr(t){ err.textContent=t; err.classList.remove("hidden"); setTimeout(()=>err.classList.add("hidden"),4500); }
function setHud(t){ hud.textContent=t; }
function showHolo(t){ holo.classList.remove("hidden"); msg.textContent=t; }
function hideHolo(){ holo.classList.add("hidden"); }
function showToast(t,ms=2500){ toast.textContent=t; toast.classList.add("show"); setTimeout(()=>toast.classList.remove("show"),ms); }
function getHash(){ try{ return decodeURIComponent((location.hash||"").replace(/^#/,"").trim()); }catch(e){ return ""; } }

let pyBridge = null;
function callPy(method, ...args){
  if(pyBridge && typeof pyBridge[method]==="function"){
    try{ pyBridge[method](...args); return true; }catch(e){}
  }
  return false;
}
if(window.QWebChannel){
  try{
    new QWebChannel(qt.webChannelTransport, ch=>{
      pyBridge = ch.objects.bridge;
    });
  }catch(e){}
}

const quotes = [
  {t:"El éxito es la suma de pequeños esfuerzos repetidos día tras día.", a:"Robert Collier"},
  {t:"La disciplina es el puente entre las metas y los logros.", a:"Jim Rohn"},
  {t:"No cuentes los días, haz que los días cuenten.", a:"Muhammad Ali"},
  {t:"El único modo de hacer un gran trabajo es amar lo que haces.", a:"Steve Jobs"},
  {t:"La mejor preparación para mañana es hacer lo mejor hoy.", a:"H. Jackson Brown"},
  {t:"Cada mañana trae nuevas posibilidades.", a:"Anónimo"},
  {t:"Tu actitud determina tu dirección.", a:"Anónimo"},
  {t:"El futuro depende de lo que hagas hoy.", a:"Gandhi"},
];

function updateClock(){
  const now = new Date();
  const h = now.getHours();
  const m = String(now.getMinutes()).padStart(2,'0');
  $("asTime").textContent = `${h}:${m}`;
  
  let greeting;
  if(h>=5 && h<12) greeting = "☀️ Buenos días";
  else if(h>=12 && h<19) greeting = "🌤️ Buenas tardes";
  else greeting = "🌙 Buenas noches";
  $("asGreeting").textContent = greeting;
  
  const days = ["domingo","lunes","martes","miércoles","jueves","viernes","sábado"];
  const months = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
  $("asDate").textContent = `${days[now.getDay()]}, ${now.getDate()} de ${months[now.getMonth()]}`;
}

function setRandomQuote(){
  const q = quotes[Math.floor(Math.random()*quotes.length)];
  $("asQuote").innerHTML = `"${q.t}"<div class="as-quote-author">— ${q.a}</div>`;
}

setInterval(updateClock, 1000);
updateClock();
setRandomQuote();

function showMenu(){
  updateClock();
  actionSheet.classList.add("show");
}
function hideMenu(){
  actionSheet.classList.remove("show");
  hideAvatarModal();
}

document.addEventListener("contextmenu", e=>{
  e.preventDefault();
  showMenu();
});

function showAvatarModal(){
  updateAvatarModal();
  $("avatarModal").classList.add("show");
}
function hideAvatarModal(){
  $("avatarModal").classList.remove("show");
}
function updateAvatarModal(){
  const list = $("avatarModalList");
  list.innerHTML = "";
  
  if(!S.avatars.length){
    list.innerHTML = '<div class="as-avatar-empty">No hay avatares en /avatar/</div>';
    return;
  }
  
  S.avatars.forEach(av=>{
    const name = av.split("/").pop().replace(".glb","");
    const isCurrent = av === S.avatar;
    const el = document.createElement("div");
    el.className = "as-avatar-item" + (isCurrent?" current":"");
    el.innerHTML = `
      <div class="as-avatar-icon">👤</div>
      <div class="as-avatar-name">${name}</div>
      ${isCurrent ? '<div class="as-avatar-current-badge">ACTIVO</div>' : ''}
    `;
    el.onclick = ()=>{
      setAvatar(av);
      hideAvatarModal();
      hideMenu();
      showToast("✓ Avatar cambiado: "+name);
    };
    list.appendChild(el);
  });
}

function menuAction(action){
  hideMenu();
  switch(action){
    case "greet":
      speakLocal("¡Hola! Soy Ania, tu asistente personal. ¿En qué puedo ayudarte?");
      break;
    case "time":
      callPy("sayTime");
      break;
    case "speak":
      const t = prompt("¿Qué quieres que lea Ania?");
      if(t && t.trim()) speakLocal(t);
      break;
    case "folder":
      if(!callPy("openFolder")) showToast("No se pudo abrir");
      break;
  }
}

function openApp(app){
  hideMenu();
  callPy("openApp", app);
  const names = {browser:"Navegador",calc:"Calculadora",notepad:"Bloc de notas",explorer:"Explorador"};
  showToast("Abriendo "+names[app]);
}

async function loadThree(){
  return new Promise(r=>{
    const a=document.createElement("script");
    a.src="/static/js/three.min.js";
    a.onload=()=>{
      const b=document.createElement("script");
      b.src="/static/js/GLTFLoader.js";
      b.onload=()=>r(!!(window.THREE && window.THREE.GLTFLoader));
      b.onerror=()=>r(false);
      document.head.appendChild(b);
    };
    a.onerror=()=>r(false);
    document.head.appendChild(a);
  });
}

function initThree(){
  if(!window.THREE) throw new Error("THREE no cargado");
  S.scene=new THREE.Scene();
  S.camera=new THREE.PerspectiveCamera(38, innerWidth/innerHeight, 0.1, 100);
  S.camera.position.set(0, 1.05, 2.7);
  S.camera.lookAt(0, 0.9, 0);

  const canvas = document.createElement("canvas");
  let ctx = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
  S.renderer=new THREE.WebGLRenderer({canvas, context:ctx, alpha:true, antialias:true, powerPreference:"high-performance"});
  S.renderer.setClearColor(0x000000, 0);
  S.renderer.setSize(innerWidth, innerHeight);
  S.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  $("view").appendChild(S.renderer.domElement);

  S.scene.add(new THREE.HemisphereLight(0xffffff, 0x111827, 1.3));
  const k=new THREE.DirectionalLight(0xffffff, 1.1); k.position.set(2.5,4,3); S.scene.add(k);
  const f=new THREE.DirectionalLight(0xffffff, 0.4); f.position.set(-2,2,1); S.scene.add(f);
  const cy=new THREE.PointLight(0x22d3ee, 1.7, 10); cy.position.set(-2.2,1.5,-1); S.scene.add(cy);
  const pu=new THREE.PointLight(0x7c3aed, 1.5, 12); pu.position.set(2.2,1,-1.5); S.scene.add(pu);

  const ring=new THREE.Mesh(
    new THREE.RingGeometry(0.55, 0.6, 64),
    new THREE.MeshBasicMaterial({color:0x22d3ee, transparent:true, opacity:0.3, side:THREE.DoubleSide})
  );
  ring.rotation.x=-Math.PI/2; ring.position.y=0.01; S.scene.add(ring);

  S.clock=new THREE.Clock();
  setupControls();
  animate();
  window.addEventListener("resize", onResize);
}

function onResize(){
  if(!S.renderer||!S.camera) return;
  S.camera.aspect = innerWidth/innerHeight;
  S.camera.updateProjectionMatrix();
  S.renderer.setSize(innerWidth, innerHeight);
  if(S.model){
    const ref = Math.min(innerWidth, innerHeight);
    const factor = Math.max(0.3, Math.min(1.5, ref / 300));
    S.model.scale.setScalar(S.baseScale * factor);
    S.scale = S.baseScale * factor;
  }
}

function setupControls(){
  const c=S.renderer.domElement;
  let drag=false, px=0, py=0, tX=0, tY=0;
  c.addEventListener("mousedown",e=>{ drag=true; S._dragging=true; px=e.clientX; py=e.clientY; });
  c.addEventListener("mousemove",e=>{
    if(!drag) return;
    tY += (e.clientX-px)*0.01;
    tX += (e.clientY-py)*0.01;
    tX = Math.max(-1.2, Math.min(1.2, tX));
    px=e.clientX; py=e.clientY;
    if(S.model){ S.model.rotation.y=tY; S.model.rotation.x=tX; }
  });
  const endDrag=()=>{ drag=false; S._dragging=false; };
  c.addEventListener("mouseup",endDrag);
  c.addEventListener("mouseleave",endDrag);
  c.addEventListener("wheel",e=>{
    e.preventDefault();
    if(!S.model) return;
    S.baseScale *= e.deltaY>0?0.92:1.08;
    S.baseScale = Math.max(0.2, Math.min(4, S.baseScale));
    onResize();
  });
}

function animate(){
  requestAnimationFrame(animate);
  if(!S.renderer) return;
  const dt=S.clock.getDelta(), t=S.clock.elapsedTime;
  
  if(S.model && !S._dragging){
    // Si está caminando, mover el modelo
    if(S.isWalking && S.currentAnim){
      S.model.position.x += S.walkDirection * S.walkSpeed;
      
      // Rebotar en los límites
      if(S.model.position.x > S.walkBounds.max){
        S.walkDirection = -1;
        S.model.rotation.y = Math.PI; // Girar
      } else if(S.model.position.x < S.walkBounds.min){
        S.walkDirection = 1;
        S.model.rotation.y = 0; // Girar
      }
    } else {
      // Rotación suave normal
      S.model.rotation.y += dt*0.18;
    }
    
    // Flotación suave
    S.model.position.y = S.baseY + Math.sin(t*1.2)*0.025;
  }
  
  if(S.mixer) S.mixer.update(dt);
  S.renderer.render(S.scene, S.camera);
}

function clearModel(){
  if(S.model && S.scene){
    S.scene.remove(S.model);
    S.model.traverse(o=>{
      if(o.geometry) o.geometry.dispose();
      if(o.material){
        if(Array.isArray(o.material)) o.material.forEach(m=>m.dispose());
        else o.material.dispose();
      }
    });
  }
  S.model=null; S.mixer=null; S.currentAnim=null;
  S.animations=[]; S.animQueue=[];
  S.isWalking=false;
}

function frame(obj){
  const b=new THREE.Box3().setFromObject(obj);
  const s=b.getSize(new THREE.Vector3());
  const max=Math.max(s.x,s.y,s.z)||1;
  S.baseScale = 1.75/max;
  const b2=new THREE.Box3().setFromObject(obj);
  const c=b2.getCenter(new THREE.Vector3());
  const s2=b2.getSize(new THREE.Vector3());
  obj.position.sub(c);
  obj.position.y += s2.y/2;
  S.baseY = obj.position.y + 0.02;
  onResize();
}

// ========== SISTEMA DE ANIMACIONES MÚLTIPLES ==========
function loadAnimations(gltf){
  S.animations = [];
  S.animQueue = [];
  
  if(!gltf.animations || gltf.animations.length === 0){
    console.log("[ANIA] No hay animaciones en este modelo");
    return;
  }
  
  console.log(`[ANIA] Detectadas ${gltf.animations.length} animaciones`);
  
  // Cargar todas las animaciones
  gltf.animations.forEach((clip, i) => {
    const name = clip.name || `Animación ${i+1}`;
    const isWalk = /walk|caminar|run|correr|mover/i.test(name);
    
    S.animations.push({
      name: name,
      clip: clip,
      isWalk: isWalk,
      played: false
    });
    
    console.log(`[ANIA] Animación ${i+1}: ${name} ${isWalk?'(CAMINATA)':''}`);
  });
  
  // Crear cola aleatoria
  shuffleAnimationQueue();
}

function shuffleAnimationQueue(){
  S.animQueue = [...S.animations];
  // Fisher-Yates shuffle
  for(let i = S.animQueue.length - 1; i > 0; i--){
    const j = Math.floor(Math.random() * (i + 1));
    [S.animQueue[i], S.animQueue[j]] = [S.animQueue[j], S.animQueue[i]];
  }
}

function playNextAnimation(){
  if(!S.mixer || S.animations.length === 0) return;
  
  // Si la cola está vacía, reiniciar
  if(S.animQueue.length === 0){
    S.animations.forEach(a => a.played = false);
    shuffleAnimationQueue();
  }
  
  // Obtener siguiente animación
  const anim = S.animQueue.shift();
  if(!anim) return;
  
  // Detener animación actual
  if(S.currentAnim){
    S.currentAnim.stop();
    S.isWalking = false;
  }
  
  // Reproducir nueva animación
  S.currentAnim = S.mixer.clipAction(anim.clip);
  S.currentAnim.setLoop(THREE.LoopOnce);
  S.currentAnim.clampWhenFinished = true;
  S.currentAnim.play();
  
  // Si es animación de caminata, activar movimiento
  if(anim.isWalk){
    S.isWalking = true;
    console.log(`[ANIA] Reproduciendo caminata: ${anim.name}`);
  } else {
    S.isWalking = false;
    console.log(`[ANIA] Reproduciendo: ${anim.name}`);
  }
  
  // Mostrar indicador
  animIndicator.textContent = `▶ ${anim.name}`;
  animIndicator.classList.add("show");
  setTimeout(() => animIndicator.classList.remove("show"), 3000);
  
  // Cuando termine, reproducir siguiente
  S.mixer.addEventListener('finished', function onFinished(e){
    if(e.action === S.currentAnim){
      S.mixer.removeEventListener('finished', onFinished);
      // Esperar un poco antes de la siguiente
      setTimeout(() => playNextAnimation(), 1500);
    }
  });
}

async function loadAvatar(path){
  S.avatar=path;
  if(!path){ showHolo("Sin avatar"); setHud("ANIA 3D"); return; }
  setHud("ANIA 3D • cargando");
  prog.style.display="block"; pbar.style.width="0%";

  if(!S.ready){
    showHolo("Cargando Three.js...");
    const ok=await loadThree();
    if(!ok){ showErr("Faltan three.min.js o GLTFLoader.js"); prog.style.display="none"; return; }
    S.ready=true;
    try{ initThree(); }
    catch(e){ showErr("WebGL: "+e.message); prog.style.display="none"; return; }
  }

  clearModel();
  showHolo("Cargando "+path.split("/").pop());

  const loader=new THREE.GLTFLoader();
  loader.load(
    "/avatar/"+encodeURI(path),
    gltf=>{
      S.model=gltf.scene;
      frame(S.model);
      
      // Cargar TODAS las animaciones
      loadAnimations(gltf);
      
      // Si hay animaciones, crear mixer y empezar
      if(S.animations.length > 0){
        S.mixer=new THREE.AnimationMixer(S.model);
        showToast(`✓ ${S.animations.length} animaciones detectadas`);
        // Empezar a reproducir animaciones
        setTimeout(() => playNextAnimation(), 1000);
      } else {
        showToast("✓ Avatar cargado (sin animaciones)");
      }
      
      S.scene.add(S.model);
      hideHolo();
      prog.style.display="none";
      const name = path.split("/").pop().replace(".glb","");
      setHud("ANIA 3D • "+name);
      if($("currentAvatarName")) $("currentAvatarName").textContent = path;
    },
    p=>{
      if(p.total>0){
        const pct=Math.round(p.loaded/p.total*100);
        showHolo("Cargando... "+pct+"%");
        pbar.style.width=pct+"%";
      }
    },
    err=>{
      console.error(err);
      showErr("Error: "+path);
      prog.style.display="none";
    }
  );
}

window.setAvatar=function(p){
  if(!p) return;
  p=String(p).replace(/^#/,"");
  location.hash=p;
  loadAvatar(p);
};

addEventListener("hashchange",()=>{
  const p=getHash();
  if(p && p!==S.avatar) loadAvatar(p);
});

async function apiGet(path){
  try{
    const r=await fetch(path,{cache:"no-store"});
    if(!r.ok) return null;
    return await r.json();
  }catch(e){ return null; }
}
async function apiPost(path,data){
  try{
    const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
    if(!r.ok) return null;
    return await r.json();
  }catch(e){ return null; }
}

function speakLocal(text){
  if(callPy("speak", text)){ showToast("🔊 Hablando..."); return true; }
  return speakViaServer(text);
}
async function speakViaServer(text){
  try{
    const r=await fetch("/api/tts",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
    if(!r.ok){ showToast("TTS no disponible"); return false; }
    const blob=await r.blob();
    new Audio(URL.createObjectURL(blob)).play();
    return true;
  }catch(e){ showToast("TTS no disponible"); return false; }
}

async function loadAvatars(){
  const d=await apiGet("/api/avatar/list");
  if(d && d.files){ S.avatars=d.files; }
}

let pomoState = {
  running:false,
  workMode:true,
  remaining:25*60,
  interval:null,
  completed:0
};

function togglePomodoro(){
  $("pomodoroPanel").classList.toggle("show");
}

function pomoUpdate(){
  const m = Math.floor(pomoState.remaining/60);
  const s = pomoState.remaining%60;
  $("pomoTime").textContent = `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
  $("pomoStatus").textContent = pomoState.workMode 
    ? `🎯 Enfoque (${pomoState.completed} completados)` 
    : "☕ Descanso";
}

function pomoToggle(){
  if(pomoState.running){
    clearInterval(pomoState.interval);
    pomoState.running = false;
    $("pomoMainBtn").textContent = "Reanudar";
  } else {
    pomoState.running = true;
    $("pomoMainBtn").textContent = "Pausar";
    pomoState.interval = setInterval(()=>{
      pomoState.remaining--;
      if(pomoState.remaining <= 0){
        clearInterval(pomoState.interval);
        pomoState.running = false;
        if(pomoState.workMode){
          pomoState.completed++;
          pomoState.workMode = false;
          pomoState.remaining = 5*60;
          speakLocal("¡Pomodoro completado! Tómate 5 minutos de descanso.");
          showToast("🍅 ¡Pomodoro completado!");
        } else {
          pomoState.workMode = true;
          pomoState.remaining = 25*60;
          speakLocal("Descanso terminado. ¡A trabajar!");
          showToast("☕ ¡De vuelta al trabajo!");
        }
        $("pomoMainBtn").textContent = "Iniciar";
      }
      pomoUpdate();
    }, 1000);
  }
}

function pomoReset(){
  clearInterval(pomoState.interval);
  pomoState.running = false;
  pomoState.workMode = true;
  pomoState.remaining = 25*60;
  $("pomoMainBtn").textContent = "Iniciar";
  pomoUpdate();
}

function pomoSkip(){
  clearInterval(pomoState.interval);
  pomoState.running = false;
  if(pomoState.workMode){
    pomoState.workMode = false;
    pomoState.remaining = 5*60;
  } else {
    pomoState.workMode = true;
    pomoState.remaining = 25*60;
  }
  $("pomoMainBtn").textContent = "Iniciar";
  pomoUpdate();
}

pomoUpdate();

let tasks = JSON.parse(localStorage.getItem('ania_tasks') || '[]');

function toggleTasks(){
  $("tasksPanel").classList.toggle("show");
  renderTasks();
}

function saveTasks(){
  localStorage.setItem('ania_tasks', JSON.stringify(tasks));
  updateTasksBadge();
}

function updateTasksBadge(){
  const pending = tasks.filter(t=>!t.done).length;
  const badge = $("tasksBadge");
  if(pending > 0){
    badge.textContent = pending;
    badge.style.display = "flex";
  } else {
    badge.style.display = "none";
  }
}

function addTask(){
  const input = $("taskInput");
  const text = input.value.trim();
  if(!text) return;
  tasks.unshift({text, done:false, id:Date.now()});
  input.value = "";
  saveTasks();
  renderTasks();
}

function toggleTask(id){
  const t = tasks.find(x=>x.id===id);
  if(t){
    t.done = !t.done;
    saveTasks();
    renderTasks();
  }
}

function deleteTask(id){
  tasks = tasks.filter(x=>x.id!==id);
  saveTasks();
  renderTasks();
}

function renderTasks(){
  const list = $("tasksList");
  list.innerHTML = "";
  
  $("tasksCount").textContent = tasks.filter(t=>!t.done).length + " pendientes";
  
  if(!tasks.length){
    list.innerHTML = '<div class="tasks-empty">✨ No hay tareas. ¡Añade una!</div>';
    return;
  }
  
  const sorted = [...tasks].sort((a,b)=>a.done-b.done);
  
  sorted.forEach(t=>{
    const el = document.createElement("div");
    el.className = "task-item" + (t.done?" done":"");
    el.innerHTML = `
      <div class="task-check ${t.done?'checked':''}" onclick="toggleTask(${t.id})">${t.done?'✓':''}</div>
      <div class="task-text">${t.text}</div>
      <button class="task-del" onclick="deleteTask(${t.id})">✕</button>
    `;
    list.appendChild(el);
  });
}

$("taskInput").addEventListener("keydown", e=>{ if(e.key==="Enter") addTask(); });

updateTasksBadge();

function toggleChat(){
  $("chat").classList.toggle("show");
  hideMenu();
  if($("chat").classList.contains("show")) $("chatIn").focus();
}
async function sendMsg(){
  const t=$("chatIn").value.trim();
  if(!t) return;
  addMsg("u",t); $("chatIn").value="";
  const d=await apiPost("/api/chat",{message:t});
  if(d && d.response){
    const clean=d.response.replace(/\*Ania.*?\*:/g,"").trim();
    addMsg("a",clean);
    speakLocal(clean);
  } else {
    const r = ["Entendido. ¿En qué más puedo ayudarte?","Interesante. Cuéntame más.","Estoy aquí para ayudarte."];
    const reply = r[Math.floor(Math.random()*r.length)];
    addMsg("a",reply);
    speakLocal(reply);
  }
}
function addMsg(who,t){
  const el=document.createElement("div");
  el.className="cm "+who;
  const lab=document.createElement("div");
  lab.className="ml"; lab.textContent=who==="u"?"Tú":"Ania";
  el.appendChild(lab);
  el.appendChild(document.createTextNode(t));
  $("chatMsgs").appendChild(el);
  $("chatMsgs").scrollTop=$("chatMsgs").scrollHeight;
}
$("chatSend").addEventListener("click",sendMsg);
$("chatIn").addEventListener("keydown",e=>{ if(e.key==="Enter") sendMsg(); });

function toggleAlarms(){
  $("alarmPanel").classList.toggle("show");
  hideMenu();
  if($("alarmPanel").classList.contains("show")) updateAlarmList();
}
function addAlarm(){
  const time = $("alarmTime").value;
  const msg = $("alarmMsg").value.trim() || "¡Alarma!";
  if(!time){ showToast("⚠️ Selecciona una hora"); return; }
  callPy("addAlarm", time, msg);
  showToast("⏰ Alarma: "+time);
  $("alarmTime").value = "";
  $("alarmMsg").value = "";
  setTimeout(updateAlarmList, 500);
}
function deleteAlarm(i){
  callPy("deleteAlarm", i);
  setTimeout(updateAlarmList, 500);
}
function updateAlarmList(){ callPy("getAlarms"); }

window.updateAlarmsUI = function(json){
  const alarms = JSON.parse(json);
  const list = $("alarmList");
  list.innerHTML = "";
  if(!alarms.length){
    list.innerHTML = '<div style="padding:14px;text-align:center;color:#64748b;font-size:10px;">Sin alarmas</div>';
    return;
  }
  alarms.forEach((al,i)=>{
    const el = document.createElement("div");
    el.className = "al-item";
    el.innerHTML = `<span class="al-time">${al.time}</span><span class="al-msg">${al.message}</span><button class="al-del" onclick="deleteAlarm(${i})">✕</button>`;
    list.appendChild(el);
  });
};

loadAvatars();
setInterval(loadAvatars, 10000);
loadAvatar(getHash() || "ania.glb");
setTimeout(updateAlarmList, 1000);
</script>
</body>
</html>
'''

def log(msg): print(f"[ANIA] {msg}")

def ensure_html():
    os.makedirs(STATIC_DIR, exist_ok=True)
    os.makedirs(AVATAR_DIR, exist_ok=True)
    with open(DESKTOP_HTML, "w", encoding="utf-8") as f:
        f.write(HTML)
    log(f"HTML creado: {DESKTOP_HTML}")

def scan_avatar():
    avs=[]
    if os.path.isdir(AVATAR_DIR):
        for r,_,fs in os.walk(AVATAR_DIR):
            for f in fs:
                if f.lower().endswith(".glb"):
                    avs.append(os.path.relpath(os.path.join(r,f), AVATAR_DIR).replace("\\","/"))
    if "ania.glb" in avs: return "ania.glb"
    return avs[0] if avs else "ania.glb"

def server_ready():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/api/status", timeout=0.6) as r:
            return r.getcode()==200
    except: return False

def start_server():
    global server_process, own_server
    if server_ready():
        log("Servidor ya activo"); return True
    if not os.path.isfile(SERVER_SCRIPT):
        log("Sin ania_server.py"); return False
    log("Iniciando servidor...")
    kwargs={"cwd":BASE_DIR,"stdout":subprocess.DEVNULL,"stderr":subprocess.DEVNULL,"stdin":subprocess.DEVNULL}
    if os.name=="nt": kwargs["creationflags"]=getattr(subprocess,"CREATE_NO_WINDOW",0)
    server_process=subprocess.Popen([sys.executable, SERVER_SCRIPT], **kwargs)
    own_server=True
    for _ in range(50):
        if server_ready(): log("Servidor listo"); return True
        if server_process.poll() is not None: break
        time.sleep(0.4)
    log("Servidor no respondió")
    return False

def stop_server():
    global server_process
    if server_process and own_server:
        try: server_process.terminate(); server_process.wait(timeout=3)
        except: pass
    server_process=None

def local_tts(text):
    if not text: return
    def worker():
        try:
            if os.path.isfile(PIPER_EXE) and PIPER_MODEL:
                os.makedirs(TEMP_DIR, exist_ok=True)
                out=os.path.join(TEMP_DIR, f"tts_{int(time.time()*1000)}.wav")
                cmd=[PIPER_EXE,"--model",PIPER_MODEL,"--output_file",out,"--length_scale","1.05"]
                proc=subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True, timeout=30)
                if proc.returncode==0 and os.path.exists(out) and os.path.getsize(out)>300:
                    if os.name=="nt":
                        import winsound
                        winsound.PlaySound(out, winsound.SND_FILENAME)
                    try: os.remove(out)
                    except: pass
                    return
        except Exception as e:
            log(f"TTS Piper error: {e}")
        try:
            import pyttsx3
            eng=pyttsx3.init()
            eng.say(text); eng.runAndWait()
        except Exception as e:
            log(f"TTS pyttsx3 error: {e}")
    threading.Thread(target=worker, daemon=True).start()

def open_avatar_folder():
    try:
        if os.name=="nt": os.startfile(AVATAR_DIR)
        elif sys.platform=="darwin": subprocess.Popen(["open", AVATAR_DIR])
        else: subprocess.Popen(["xdg-open", AVATAR_DIR])
    except Exception as e:
        log(f"Error abriendo carpeta: {e}")

def open_system_app(app_name):
    try:
        apps = {
            "browser": "start msedge" if os.name=="nt" else "xdg-open https://google.com",
            "calc": "calc.exe" if os.name=="nt" else "gnome-calculator",
            "notepad": "notepad.exe" if os.name=="nt" else "gedit",
            "explorer": "explorer.exe" if os.name=="nt" else "nautilus",
        }
        cmd = apps.get(app_name, "")
        if cmd:
            if os.name=="nt":
                subprocess.Popen(cmd, shell=True)
            else:
                subprocess.Popen(cmd.split())
    except Exception as e:
        log(f"Error abriendo app: {e}")

def say_current_time():
    now = datetime.now()
    h, m = now.hour, now.minute
    if h == 0: base, period = "las doce", "de la noche"
    elif h == 1: base, period = "la una", "de la madrugada"
    elif h == 12: base, period = "las doce", "del mediodía"
    elif h < 12: base, period = f"las {h}", "de la mañana"
    else:
        h12 = h - 12
        base = "la una" if h12 == 1 else f"las {h12}"
        period = "de la tarde" if h < 21 else "de la noche"
    if m == 0: text = f"Son {base} {period}"
    elif m == 1: text = f"Son {base} y un minuto {period}"
    elif m == 15: text = f"Son {base} y cuarto {period}"
    elif m == 30: text = f"Son {base} y media {period}"
    else: text = f"Son {base} y {m} minutos {period}"
    local_tts(text)

def announce_hour_loop():
    global last_hour_announced
    while True:
        now = datetime.now()
        if now.minute == 0 and now.hour != last_hour_announced:
            last_hour_announced = now.hour
            say_current_time()
        time.sleep(30)

def listen_for_commands(webview_ref):
    try:
        from vosk import Model, KaldiRecognizer
        import pyaudio
    except ImportError:
        log("Vosk/PyAudio no instalados")
        return
    if not os.path.isdir(VOSK_MODEL_DIR):
        log("Modelo Vosk no encontrado")
        return
    
    try:
        model = Model(VOSK_MODEL_DIR)
        rec = KaldiRecognizer(model, 16000)
        
        # Intentar con diferentes dispositivos de audio
        p = pyaudio.PyAudio()
        stream = None
        
        # Intentar dispositivo por defecto
        try:
            stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
        except Exception as e:
            log(f"Error abriendo audio por defecto: {e}")
            # Intentar con índice específico
            for i in range(p.get_device_count()):
                try:
                    info = p.get_device_info_by_index(i)
                    if info['maxInputChannels'] > 0:
                        stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, 
                                      input=True, input_device_index=i, frames_per_buffer=8000)
                        log(f"Usando dispositivo de audio #{i}: {info['name']}")
                        break
                except:
                    continue
        
        if not stream:
            log("No se pudo abrir ningún dispositivo de audio. STT desactivado.")
            return
        
        stream.start_stream()
        log("🎤 Escuchando 'Ania'...")
        last_wake = 0
        while True:
            try:
                data = stream.read(4000, exception_on_overflow=False)
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    text = result.get('text', '').lower()
                    if ('ania' in text or 'anya' in text) and time.time() - last_wake > 5:
                        last_wake = time.time()
                        local_tts("¿En qué puedo ayudarte?")
                    elif time.time() - last_wake < 10:
                        if 'hora' in text: say_current_time()
                        elif 'hola' in text or 'saluda' in text:
                            local_tts("¡Hola! Soy Ania.")
            except Exception as e:
                if "Unanticipated host error" in str(e):
                    log("Error de audio. Desactivando STT.")
                    break
                continue
    except Exception as e:
        log(f"STT error: {e}")

def main():
    try:
        from PyQt5.QtCore import Qt, QUrl, QObject, pyqtSlot, QTimer
        from PyQt5.QtGui import QColor
        from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy
        from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEnginePage, QWebEngineSettings
        from PyQt5.QtWebChannel import QWebChannel
    except Exception as e:
        log("Falta PyQt5 o PyQtWebEngine")
        log(f"Error: {e}")
        return

    ensure_html()
    avatar=scan_avatar()
    log(f"Avatar: {avatar}")
    start_server()

    app=QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    screen = app.primaryScreen()
    screen_geo = screen.availableGeometry()
    screen_w = screen_geo.width()
    screen_h = screen_geo.height()

    class PyBridge(QObject):
        @pyqtSlot(str)
        def speak(self, text): local_tts(text)
        @pyqtSlot()
        def openFolder(self): open_avatar_folder()
        @pyqtSlot()
        def sayTime(self): say_current_time()
        @pyqtSlot(str)
        def openApp(self, app_name): open_system_app(app_name)
        @pyqtSlot(str, str)
        def addAlarm(self, time_str, message):
            global alarms
            alarms.append({"time": time_str, "message": message})
        @pyqtSlot(int)
        def deleteAlarm(self, index):
            global alarms
            if 0 <= index < len(alarms): alarms.pop(index)
        @pyqtSlot()
        def getAlarms(self): pass

    bridge = PyBridge()

    class TitleBar(QFrame):
        def __init__(self, win):
            super().__init__()
            self.win=win; self._drag=None
            self.setFixedHeight(24)
            self.setStyleSheet("QFrame { background-color:rgba(15,23,42,220); border-bottom:1px solid rgba(34,211,238,90); }")
            lay=QHBoxLayout(self); lay.setContentsMargins(8,0,8,0); lay.setSpacing(6)
            dot=QLabel("●"); dot.setStyleSheet("color:#22d3ee; font-size:9px;")
            title=QLabel("ANIA 3D PRO"); title.setStyleSheet("color:#e5e7eb; font-size:10px; font-weight:600;")
            cb=QPushButton("✕"); cb.setFixedSize(20,16); cb.setCursor(Qt.PointingHandCursor)
            cb.setStyleSheet("""
                QPushButton { background:transparent; color:#94a3b8; border:none; border-radius:4px; font-size:11px; font-weight:600; }
                QPushButton:hover { background:rgba(239,68,68,120); color:#fca5a5; }
            """)
            cb.clicked.connect(win.close)
            lay.addWidget(dot); lay.addWidget(title); lay.addStretch(1); lay.addWidget(cb)
        def mousePressEvent(self,e):
            if e.button()==Qt.LeftButton:
                self._drag=e.globalPos()-self.win.frameGeometry().topLeft(); e.accept()
        def mouseMoveEvent(self,e):
            if self._drag and e.buttons()&Qt.LeftButton:
                self.win.move(e.globalPos()-self._drag); e.accept()
        def mouseReleaseEvent(self,e): self._drag=None

    class MainWindow(QWidget):
        def __init__(self, url):
            super().__init__()
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.resize(260, 320)
            win_w, win_h = 260, 320
            x = screen_w - win_w - 20
            y = screen_h - win_h - 20
            self.move(x, y)
            self.setMinimumSize(160, 200)
            self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

            lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
            self.tb=TitleBar(self); lay.addWidget(self.tb)

            self.view=QWebEngineView()
            self.page=QWebEnginePage(self)
            try: self.page.setBackgroundColor(QColor(0,0,0,0))
            except: pass
            self.view.setPage(self.page)

            s=self.view.settings()
            for n in ["WebGLEnabled","JavascriptEnabled","LocalStorageEnabled","Accelerated2dCanvasEnabled","LocalContentCanAccessRemoteUrls"]:
                a=getattr(QWebEngineSettings,n,None)
                if a:
                    try: s.setAttribute(a,True)
                    except: pass

            self.view.setStyleSheet("background:transparent;")

            self.channel = QWebChannel(self.page)
            self.channel.registerObject("bridge", bridge)
            self.page.setWebChannel(self.channel)

            lay.addWidget(self.view)
            self.view.load(QUrl(url))

            self.alarm_timer = QTimer()
            self.alarm_timer.timeout.connect(self.check_alarms)
            self.alarm_timer.start(30000)

        def check_alarms(self):
            global alarms
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            for alarm in alarms[:]:
                if alarm["time"] == current_time:
                    log(f"⏰ Alarma: {alarm['message']}")
                    local_tts(f"¡Alarma! {alarm['message']}")
                    alarms.remove(alarm)
                    alarms_json = json.dumps(alarms)
                    self.view.page().runJavaScript(f"updateAlarmsUI('{alarms_json}')")

        def closeEvent(self,e):
            stop_server(); e.accept()

    url=f"http://127.0.0.1:8080/static/desktop_avatar.html#{avatar}"
    log(f"Abriendo: {url}")

    win=MainWindow(url)
    win.show()

    threading.Thread(target=listen_for_commands, args=(win.view,), daemon=True).start()
    threading.Thread(target=announce_hour_loop, daemon=True).start()

    log("="*60)
    log("ANIA 3D PRO v6 - Animaciones Múltiples")
    log("="*60)
    log("✓ Sistema de animaciones múltiples")
    log("✓ Reproducción aleatoria de animaciones")
    log("✓ Detección de animaciones de caminata")
    log("✓ Movimiento del avatar dentro de la ventana")
    log("✓ Indicador de animación actual")
    log("✓ Cola automática de animaciones")
    log("")
    log("CONTROLES:")
    log("  • Clic derecho: abre menú tipo smartphone")
    log("  • Barra superior: arrastra ventana")
    log("  • Rueda: zoom del avatar")
    log("  • Arrastrar modelo: rotar")
    log("")

    sys.exit(app.exec_())

if __name__=="__main__":
    main()