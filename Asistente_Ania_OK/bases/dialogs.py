# bases/ui/dialogs.py
# ============================================================
# TODOS LOS DIÁLOGOS DE LA APLICACIÓN
# ============================================================
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime, timedelta
import json
import traceback
import random

# ------------------------------------------------------------
# DIALOGO DE MISIONES
# ------------------------------------------------------------
def show_missions_dialog(parent, mission_system, level_system, diary_system, open_windows_dict):
    window_id = "show_missions"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        if not mission_system:
            messagebox.showinfo("Información", "El sistema de misiones no está disponible.")
            return

        dialog = tk.Toplevel(parent)
        mood_info = mission_system.get_mood_display_info()
        dialog.title(f"🎯 Misiones de Ania - Estado: {mood_info['state'].capitalize()} {mood_info['emoji']}")
        dialog.geometry("800x700")
        open_windows_dict[window_id] = dialog

        dialog.attributes('-topmost', True)
        dialog.focus_force()

        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        active_frame = ttk.Frame(notebook)
        notebook.add(active_frame, text="🎯 Activas")
        _create_missions_tab(active_frame, mission_system, "active")

        daily_frame = ttk.Frame(notebook)
        notebook.add(daily_frame, text="📅 Diarias")
        _create_missions_tab(daily_frame, mission_system, "daily")

        mood_frame = ttk.Frame(notebook)
        notebook.add(mood_frame, text="🎭 Estado")
        _create_mood_tab(mood_frame, mission_system)

        collection_frame = ttk.Frame(notebook)
        notebook.add(collection_frame, text="📚 Colecciones")
        _create_collections_tab(collection_frame, mission_system)

        event_frame = ttk.Frame(notebook)
        notebook.add(event_frame, text="🎉 Eventos")
        _create_events_tab(event_frame, mission_system)

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass

        tk.Button(dialog, text="✨ Cerrar", command=on_closing, font=("Arial", 10), bg="#8B0000", fg="white", width=20).pack(pady=10)
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error en diálogo de misiones: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

def _create_missions_tab(parent, mission_system, tab_type):
    if not mission_system:
        ttk.Label(parent, text="Sistema de misiones no disponible", font=("Arial", 12)).pack(pady=50)
        return

    canvas = tk.Canvas(parent, bg='white')
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    content_frame = ttk.Frame(canvas)
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=content_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    if tab_type == "active":
        missions = mission_system.get_active_missions()
    elif tab_type == "daily":
        missions = mission_system.get_daily_missions()
    else:
        missions = []

    if not missions:
        ttk.Label(content_frame, text="No hay misiones disponibles", font=("Arial", 12)).pack(pady=50)
        return

    for mission in missions:
        _create_mission_widget(content_frame, mission)

def _create_mission_widget(parent, mission):
    frame = ttk.LabelFrame(parent, text=f"{mission.get('name', 'Misión')}")
    frame.pack(fill=tk.X, padx=5, pady=5, ipadx=5, ipady=5)
    ttk.Label(frame, text=mission.get("description", ""), font=("Arial", 10)).pack(anchor=tk.W, padx=5, pady=(5, 0))

    progress_frame = ttk.Frame(frame)
    progress_frame.pack(fill=tk.X, padx=5, pady=5)
    progress = mission.get("progress", 0)
    total = mission.get("total", 1)
    percentage = mission.get("percentage", 0)

    if total > 1:
        progress_bar = ttk.Progressbar(progress_frame, length=200, mode='determinate', maximum=100)
        progress_bar.pack(side=tk.LEFT, padx=(0, 10))
        progress_bar['value'] = percentage
        ttk.Label(progress_frame, text=f"{progress}/{total} ({percentage:.1f}%)").pack(side=tk.LEFT)
    else:
        ttk.Label(progress_frame, text=f"Progreso: {progress}/{total}").pack(side=tk.LEFT)

    reward = mission.get("reward", {})
    if reward:
        reward_frame = ttk.Frame(frame)
        reward_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        ttk.Label(reward_frame, text="Recompensa:", font=("Arial", 9, "bold")).pack(side=tk.LEFT)
        rewards_text = []
        if "xp" in reward and reward["xp"] > 0:
            rewards_text.append(f"✨ {reward['xp']} XP")
        if "coins" in reward and reward["coins"] > 0:
            rewards_text.append(f"🪙 {reward['coins']} monedas")
        if "title" in reward:
            rewards_text.append(f"👑 {reward['title']}")
        if rewards_text:
            ttk.Label(reward_frame, text=" | ".join(rewards_text)).pack(side=tk.LEFT, padx=(5, 0))

def _create_mood_tab(parent, mission_system):
    if not mission_system:
        ttk.Label(parent, text="Sistema de estados de ánimo no disponible", font=("Arial", 12)).pack(pady=50)
        return
    mood_info = mission_system.get_mood_display_info()
    stats = mission_system.get_statistics()
    main_frame = ttk.Frame(parent)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    current_frame = ttk.LabelFrame(main_frame, text="Estado Actual")
    current_frame.pack(fill=tk.X, pady=(0, 10))
    content_frame = ttk.Frame(current_frame)
    content_frame.pack(fill=tk.X, padx=10, pady=10)

    mood_frame = ttk.Frame(content_frame)
    mood_frame.pack(fill=tk.X, pady=5)
    ttk.Label(mood_frame, text=f"{mood_info['emoji']}", font=("Arial", 24)).pack(side=tk.LEFT, padx=(0, 10))
    ttk.Label(mood_frame, text=f"{mood_info['display_name']}", font=("Arial", 16, "bold")).pack(side=tk.LEFT)
    ttk.Label(content_frame, text=mood_info['description'], font=("Arial", 10), wraplength=400).pack(pady=5)

    effects_frame = ttk.LabelFrame(main_frame, text="Efectos Activos")
    effects_frame.pack(fill=tk.X, pady=(0, 10))
    effects_content = ttk.Frame(effects_frame)
    effects_content.pack(fill=tk.X, padx=10, pady=10)
    effects = mood_info.get('effects', {})
    for effect_name, effect_value in effects.items():
        effect_row = ttk.Frame(effects_content)
        effect_row.pack(fill=tk.X, pady=2)
        ttk.Label(effect_row, text=effect_name.replace('_', ' ').title(), width=30, anchor=tk.W).pack(side=tk.LEFT)
        ttk.Label(effect_row, text=f"{effect_value:.2f}x").pack(side=tk.LEFT)

def _create_collections_tab(parent, mission_system):
    if not mission_system:
        ttk.Label(parent, text="Sistema de colecciones no disponible", font=("Arial", 12)).pack(pady=50)
        return
    stats = mission_system.get_statistics()
    collections = stats.get('collections', {})
    canvas = tk.Canvas(parent, bg='white')
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    content_frame = ttk.Frame(canvas)
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=content_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    if not collections:
        ttk.Label(content_frame, text="No hay colecciones disponibles", font=("Arial", 12)).pack(pady=50)
        return

    for collection_name, items in collections.items():
        if isinstance(items, list):
            collection_frame = ttk.LabelFrame(content_frame, text=f"{collection_name.replace('_', ' ').title()}")
            collection_frame.pack(fill=tk.X, padx=5, pady=5, ipadx=5, ipady=5)
            if items:
                items_text = ", ".join(str(item) for item in items[:10])
                if len(items) > 10:
                    items_text += f" ... y {len(items) - 10} más"
                ttk.Label(collection_frame, text=items_text, font=("Arial", 9), wraplength=500).pack(padx=5, pady=5)
                ttk.Label(collection_frame, text=f"Total: {len(items)} items", font=("Arial", 9, "bold")).pack(padx=5, pady=(0, 5))
            else:
                ttk.Label(collection_frame, text="Vacío", font=("Arial", 9), foreground="gray").pack(padx=5, pady=5)
        elif isinstance(items, int):
            counter_frame = ttk.Frame(content_frame)
            counter_frame.pack(fill=tk.X, padx=5, pady=5)
            ttk.Label(counter_frame, text=f"{collection_name.replace('_', ' ').title()}:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
            ttk.Label(counter_frame, text=f" {items}", font=("Arial", 10)).pack(side=tk.LEFT, padx=(5, 0))

def _create_events_tab(parent, mission_system):
    if not mission_system:
        ttk.Label(parent, text="Sistema de eventos no disponible", font=("Arial", 12)).pack(pady=50)
        return
    stats = mission_system.get_statistics()
    events_stats = stats.get('events', {})
    main_frame = ttk.Frame(parent)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    multiplier_frame = ttk.LabelFrame(main_frame, text="Multiplicador de Recompensas")
    multiplier_frame.pack(fill=tk.X, pady=(0, 10))
    multiplier_content = ttk.Frame(multiplier_frame)
    multiplier_content.pack(fill=tk.X, padx=10, pady=10)
    multiplier = stats.get('reward_multiplier', 1.0)
    ttk.Label(multiplier_content, text=f"×{multiplier}", font=("Arial", 24, "bold"),
               foreground="green" if multiplier > 1.0 else "black").pack()
    ttk.Label(multiplier_content, text="Todas las recompensas de misiones se multiplican por este valor",
               font=("Arial", 9)).pack()

    stats_frame = ttk.LabelFrame(main_frame, text="Estadísticas de Eventos")
    stats_frame.pack(fill=tk.X, pady=(0, 10))
    stats_content = ttk.Frame(stats_frame)
    stats_content.pack(fill=tk.X, padx=10, pady=10)
    rows = [("Eventos activos:", f"{events_stats.get('active', 0)}"),
            ("Próximos eventos:", f"{events_stats.get('upcoming', 0)}"),
            ("Eventos pasados:", f"{events_stats.get('past', 0)}"),
            ("Eventos estacionales:", f"{events_stats.get('seasonal', 0)}")]
    for label, value in rows:
        row_frame = ttk.Frame(stats_content)
        row_frame.pack(fill=tk.X, pady=2)
        ttk.Label(row_frame, text=label, width=25, anchor=tk.W).pack(side=tk.LEFT)
        ttk.Label(row_frame, text=value).pack(side=tk.LEFT)

    info_frame = ttk.LabelFrame(main_frame, text="Información")
    info_frame.pack(fill=tk.X)
    info_content = ttk.Frame(info_frame)
    info_content.pack(fill=tk.X, padx=10, pady=10)
    info_text = ("✨ Los eventos especiales activan multiplicadores de recompensa\n"
                 "🎯 Completa misiones durante eventos para obtener mejores recompensas\n"
                 "📅 Los eventos estacionales cambian automáticamente cada temporada\n"
                 "🎁 Los eventos pueden desbloquear misiones y recompensas exclusivas")
    ttk.Label(info_content, text=info_text, font=("Arial", 9), justify=tk.LEFT).pack()

# ------------------------------------------------------------
# DIALOGO DE ESTADÍSTICAS
# ------------------------------------------------------------
def show_stats_dialog(parent, level_system, diary_system, mission_system, open_windows_dict):
    window_id = "show_stats"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        stats = level_system.get_statistics()
        diary_stats = {}
        if hasattr(diary_system, 'get_statistics'):
            diary_stats = diary_system.get_statistics()
        else:
            diary_stats = {"diary": {"total_entries": 0, "word_count": 0, "themes_covered": 0,
                                     "emotional_tone": "neutral", "last_entry": ""}}
        mission_stats = {}
        if mission_system:
            mission_stats = mission_system.get_statistics()

        progress = stats.get("progress", {"percent": 0, "xp_needed": 0, "next_level": None, "next_title": ""})

        dialog = tk.Toplevel(parent)
        dialog.title(f"Progreso de Ania - Nivel {stats.get('level', 1)}")
        dialog.geometry("700x600")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="📊 Estadísticas")
        ttk.Label(stats_frame, text=f"Nivel {stats.get('level', 1)} - {stats.get('title', 'Ania Principiante')}",
                  font=("Arial", 14, "bold")).pack(pady=10)
        progress_frame = ttk.Frame(stats_frame)
        progress_frame.pack(fill=tk.X, padx=20, pady=5)
        ttk.Label(progress_frame, text="Progreso al siguiente nivel:").pack(anchor=tk.W)
        progress_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate', maximum=100)
        progress_bar.pack(pady=5)
        progress_bar['value'] = progress.get("percent", 0)
        ttk.Label(progress_frame, text=f"{progress.get('percent', 0):.1f}% - {progress.get('xp_needed', 0)} XP restantes").pack()
        exp_frame = ttk.Frame(stats_frame)
        exp_frame.pack(fill=tk.X, padx=20, pady=10)
        ttk.Label(exp_frame, text=f"Experiencia total: {stats.get('total_experience', 0):,} XP",
                  font=("Arial", 11)).pack(anchor=tk.W)
        ttk.Label(exp_frame, text=f"Experiencia actual: {stats.get('experience', 0):,} XP").pack(anchor=tk.W)
        ttk.Label(exp_frame, text=f"Racha actual: {stats.get('streak_days', 0)} días consecutivos").pack(anchor=tk.W)

        specs_frame = ttk.Frame(notebook)
        notebook.add(specs_frame, text="🎯 Especializaciones")
        specs = stats.get("specializations", {})
        spec_titles = stats.get("specialization_titles", {})
        for category, points in specs.items():
            cat_frame = ttk.Frame(specs_frame)
            cat_frame.pack(fill=tk.X, padx=20, pady=5)
            title = spec_titles.get(category, "Novato")
            ttk.Label(cat_frame, text=f"{category.capitalize()}: {title}", font=("Arial", 11)).pack(anchor=tk.W)
            spec_progress = min(100, (points % 100))
            spec_bar = ttk.Progressbar(cat_frame, length=300, mode='determinate', maximum=100)
            spec_bar.pack(pady=2)
            spec_bar['value'] = spec_progress
            ttk.Label(cat_frame, text=f"{points} puntos").pack(anchor=tk.W)

        achievements_frame = ttk.Frame(notebook)
        notebook.add(achievements_frame, text="🏆 Logros")
        ttk.Label(achievements_frame, text=f"Habilidades desbloqueadas: {stats.get('unlocked_abilities', 0)}",
                  font=("Arial", 11)).pack(pady=5)
        ttk.Label(achievements_frame, text=f"Outfits desbloqueados: {stats.get('unlocked_outfits', 0)}").pack(pady=2)
        ttk.Label(achievements_frame, text=f"Metas diarias completadas: {stats.get('daily_goals_completed', 0)}").pack(pady=2)
        ttk.Label(achievements_frame, text=f"Subidas de nivel: {stats.get('level_up_history', 0)}").pack(pady=2)
        if mission_stats and 'missions' in mission_stats:
            mission_data = mission_stats['missions']
            ttk.Label(achievements_frame, text="-"*40).pack(pady=5)
            ttk.Label(achievements_frame, text="🎯 Misiones:", font=("Arial", 11, "bold")).pack(pady=2)
            ttk.Label(achievements_frame, text=f"Misiones completadas: {mission_data.get('total_completed', 0)}").pack(pady=1)
            ttk.Label(achievements_frame, text=f"Racha diaria: {mission_data.get('daily_streak', 0)} días").pack(pady=1)
            ttk.Label(achievements_frame, text=f"Colecciones completadas: {mission_data.get('collections_completed', 0)}").pack(pady=1)
            ttk.Label(achievements_frame, text=f"Secretos encontrados: {mission_data.get('secret_found', 0)}").pack(pady=1)

        diary_frame = ttk.Frame(notebook)
        notebook.add(diary_frame, text="📖 Diario")
        diary_data = diary_stats.get("diary", {})
        ttk.Label(diary_frame, text=f"Entradas totales: {diary_data.get('total_entries', 0)}",
                  font=("Arial", 11)).pack(pady=5)
        ttk.Label(diary_frame, text=f"Palabras escritas: {diary_data.get('word_count', 0):,}").pack(pady=2)
        ttk.Label(diary_frame, text=f"Temas cubiertos: {diary_data.get('themes_covered', 0)}").pack(pady=2)
        ttk.Label(diary_frame, text=f"Tono emocional: {diary_data.get('emotional_tone', 'neutral')}").pack(pady=2)
        if diary_data.get('last_entry'):
            try:
                last_date = datetime.fromisoformat(diary_data['last_entry']).strftime("%d/%m/%Y %H:%M")
                ttk.Label(diary_frame, text=f"Última entrada: {last_date}").pack(pady=2)
            except:
                pass

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass
        tk.Button(dialog, text="✨ Cerrar", command=on_closing, font=("Arial", 10), bg="#8B0000", fg="white", width=20).pack(pady=10)
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error en diálogo de estadísticas: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

# ------------------------------------------------------------
# DIALOGO DEL DIARIO
# ------------------------------------------------------------
def show_diary_dialog(parent, diary_system, level_system, open_windows_dict):
    window_id = "show_diary"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        dialog = tk.Toplevel(parent)
        dialog.title("📖 Diario de Ania")
        dialog.geometry("800x700")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas = tk.Canvas(main_frame, bg='white')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        content_frame = ttk.Frame(canvas)
        content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        diary_entries = []
        if hasattr(diary_system, 'diary'):
            diary_entries = diary_system.diary.get("entries", [])

        if not diary_entries:
            ttk.Label(content_frame, text="El diario está vacío", font=("Arial", 12)).pack(pady=50)
        else:
            sorted_entries = sorted(diary_entries, key=lambda x: x.get("timestamp", ""), reverse=True)
            for entry in sorted_entries[:20]:
                entry_frame = ttk.LabelFrame(content_frame, text=f"{entry.get('date', 'Fecha desconocida')} - {entry.get('time', '')}")
                entry_frame.pack(fill=tk.X, padx=5, pady=5, ipadx=5, ipady=5)
                meta_frame = ttk.Frame(entry_frame)
                meta_frame.pack(fill=tk.X, padx=5, pady=2)
                ttk.Label(meta_frame, text=f"Categoría: {entry.get('category', 'general')}", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
                ttk.Label(meta_frame, text=f"Estado: {entry.get('mood', 'neutral')}").pack(side=tk.LEFT, padx=5)
                content_text = scrolledtext.ScrolledText(entry_frame, height=4, wrap=tk.WORD, font=("Arial", 10))
                content_text.pack(fill=tk.X, padx=5, pady=5)
                content_text.insert("1.0", entry.get("content", ""))
                content_text.config(state='disabled')
                tags = entry.get("tags", [])
                if tags:
                    tags_frame = ttk.Frame(entry_frame)
                    tags_frame.pack(fill=tk.X, padx=5, pady=2)
                    ttk.Label(tags_frame, text="Etiquetas:", font=("Arial", 9)).pack(side=tk.LEFT)
                    for tag in tags:
                        ttk.Label(tags_frame, text=f" #{tag}", font=("Arial", 8)).pack(side=tk.LEFT, padx=2)

        buttons_frame = ttk.Frame(dialog)
        buttons_frame.pack(fill=tk.X, padx=10, pady=10)
        def add_entry():
            _add_manual_diary_entry(dialog, diary_system, level_system, open_windows_dict)
        ttk.Button(buttons_frame, text="✍️ Nueva Entrada", command=add_entry).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="📤 Exportar Diario", command=lambda: _export_diary(diary_system, parent)).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="🗑️ Limpiar Diario", command=lambda: _clear_diary(diary_system, parent, open_windows_dict, dialog)).pack(side=tk.LEFT, padx=5)

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass
        ttk.Button(buttons_frame, text="❌ Cerrar", command=on_closing).pack(side=tk.RIGHT, padx=5)
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error en diálogo del diario: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

def _add_manual_diary_entry(parent, diary_system, level_system, open_windows_dict):
    window_id = "add_diary_entry"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        dialog = tk.Toplevel(parent)
        dialog.title("✍️ Nueva Entrada en el Diario")
        dialog.geometry("500x500")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        ttk.Label(main_frame, text="Contenido:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(0, 5))
        content_text = scrolledtext.ScrolledText(main_frame, height=10, wrap=tk.WORD, font=("Arial", 10))
        content_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cat_frame = ttk.Frame(main_frame)
        cat_frame.pack(fill=tk.X, pady=5)
        ttk.Label(cat_frame, text="Categoría:").pack(side=tk.LEFT, padx=(0, 10))
        category_var = tk.StringVar(value="general")
        categories = ["general", "personal", "work", "learning", "entertainment", "health", "reflection", "achievement", "system"]
        category_combo = ttk.Combobox(cat_frame, textvariable=category_var, values=categories, state="readonly", width=20)
        category_combo.pack(side=tk.LEFT)

        mood_frame = ttk.Frame(main_frame)
        mood_frame.pack(fill=tk.X, pady=5)
        ttk.Label(mood_frame, text="Estado de ánimo:").pack(side=tk.LEFT, padx=(0, 10))
        mood_var = tk.StringVar(value="neutral")
        moods = ["happy", "neutral", "sad", "excited", "calm", "thoughtful", "inspired", "tired", "motivated"]
        mood_combo = ttk.Combobox(mood_frame, textvariable=mood_var, values=moods, state="readonly", width=20)
        mood_combo.pack(side=tk.LEFT)

        tags_frame = ttk.Frame(main_frame)
        tags_frame.pack(fill=tk.X, pady=5)
        ttk.Label(tags_frame, text="Etiquetas (separadas por comas):").pack(side=tk.LEFT, padx=(0, 10))
        tags_entry = ttk.Entry(tags_frame, width=30)
        tags_entry.pack(side=tk.LEFT)
        tags_entry.insert(0, "manual_entry")

        def save_entry():
            content = content_text.get("1.0", tk.END).strip()
            if not content:
                messagebox.showwarning("Advertencia", "Por favor escribe algo en el contenido.")
                return
            tags = [tag.strip() for tag in tags_entry.get().split(",") if tag.strip()]
            if hasattr(diary_system, 'add_diary_entry'):
                diary_system.add_diary_entry(content=content, category=category_var.get(), mood=mood_var.get(), tags=tags)
                if level_system:
                    level_system.add_experience(15, "reflection", "Entrada manual en diario")
                messagebox.showinfo("Éxito", "Entrada guardada en el diario.", parent=dialog)
                dialog.destroy()
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=10)
        ttk.Button(buttons_frame, text="💾 Guardar", command=save_entry).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="❌ Cancelar", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error agregando entrada manual: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

def _export_diary(diary_system, parent):
    try:
        file_path = filedialog.asksaveasfilename(defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"ania_diary_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
        if file_path and hasattr(diary_system, 'diary'):
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(diary_system.diary, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Exportar", f"Diario exportado a: {file_path}", parent=parent)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo exportar el diario: {e}")

def _clear_diary(diary_system, parent, open_windows_dict, dialog):
    if messagebox.askyesno("Confirmar", "¿Estás seguro de que quieres limpiar todo el diario?\nEsta acción no se puede deshacer.", parent=parent):
        try:
            if hasattr(diary_system, 'diary'):
                diary_system.diary["entries"] = []
                diary_system.diary["entry_count"] = 0
                diary_system.diary["word_count"] = 0
                diary_system.diary["themes_covered"] = []
                if hasattr(diary_system, 'save_all'):
                    diary_system.save_all()
                messagebox.showinfo("Limpiar", "Diario limpiado.", parent=parent)
                if "show_diary" in open_windows_dict:
                    try:
                        open_windows_dict["show_diary"].destroy()
                    except:
                        pass
                    del open_windows_dict["show_diary"]
                dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo limpiar el diario: {e}")

# ------------------------------------------------------------
# DIALOGO DE TAREAS (RECORDATORIOS) - VERSIÓN COMPLETA
# ------------------------------------------------------------
def show_tasks_dialog(parent, task_manager, open_windows_dict, add_reminder_callback, add_recurring_reminder_callback):
    window_id = "show_tasks"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        tasks = task_manager.get_tasks() if hasattr(task_manager, 'get_tasks') else []
        dialog = tk.Toplevel(parent)
        dialog.title("📋 Recordatorios")
        dialog.geometry("800x500")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(title_frame, text="📋 Mis Recordatorios", font=("Arial", 16, "bold")).pack(side=tk.LEFT)
        if tasks:
            stats = task_manager.get_statistics() if hasattr(task_manager, 'get_statistics') else {}
            stats_text = f"Total: {stats.get('total_tasks', 0)} | Pendientes hoy: {stats.get('today_tasks', 0)}"
            ttk.Label(title_frame, text=stats_text, font=("Arial", 10), foreground="#27ae60").pack(side=tk.RIGHT)

        if not tasks:
            ttk.Label(main_frame, text="✨ No hay recordatorios pendientes\n\n¡Agrega tu primer recordatorio!",
                      font=("Arial", 12), justify=tk.CENTER).pack(pady=50)
        else:
            notebook = ttk.Notebook(main_frame)
            notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
            all_frame = ttk.Frame(notebook)
            notebook.add(all_frame, text="📋 Todos")
            today_frame = ttk.Frame(notebook)
            notebook.add(today_frame, text="📅 Hoy")
            upcoming_frame = ttk.Frame(notebook)
            notebook.add(upcoming_frame, text="⏰ Próximos")
            recurring_frame = ttk.Frame(notebook)
            notebook.add(recurring_frame, text="🔄 Recurrentes")

            # Construir un diccionario de tareas por id para recuperarlas fácilmente
            tasks_by_id = {t.get('id'): t for t in tasks if 'id' in t}
            # Usaremos las funciones auxiliares internas
            _populate_tasks_tab(all_frame, tasks, tasks_by_id, task_manager, open_windows_dict, dialog)
            # Obtener tareas de hoy
            today_tasks = task_manager.get_tasks_by_date() if hasattr(task_manager, 'get_tasks_by_date') else []
            _populate_tasks_tab(today_frame, today_tasks, tasks_by_id, task_manager, open_windows_dict, dialog)
            # Próximas
            upcoming_tasks = _get_upcoming_tasks(tasks)
            _populate_tasks_tab(upcoming_frame, upcoming_tasks, tasks_by_id, task_manager, open_windows_dict, dialog)
            # Recurrentes
            recurring_tasks = [t for t in tasks if "repeat" in t or t.get("type") == "recurring"]
            _populate_tasks_tab(recurring_frame, recurring_tasks, tasks_by_id, task_manager, open_windows_dict, dialog)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(button_frame, text="➕ Nuevo recordatorio", command=add_reminder_callback).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Nuevo recurrente", command=add_recurring_reminder_callback).pack(side=tk.LEFT, padx=5)
        if tasks:
            ttk.Button(button_frame, text="🗑️ Limpiar completados", command=lambda: _clear_completed_and_close(task_manager, dialog)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="❌ Cerrar", command=lambda: _close_window(window_id, dialog, open_windows_dict)).pack(side=tk.RIGHT, padx=5)

        dialog.protocol("WM_DELETE_WINDOW", lambda: _close_window(window_id, dialog, open_windows_dict))

    except Exception as e:
        print(f"Error en diálogo de tareas: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

def _populate_tasks_tab(parent, tasks, tasks_by_id, task_manager, open_windows_dict, main_dialog):
    if not tasks:
        ttk.Label(parent, text="✨ No hay tareas en esta categoría", font=("Arial", 10),
                  foreground="#7f8c8d").pack(pady=20)
        return

    paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
    paned.pack(fill=tk.BOTH, expand=True)

    left_frame = ttk.Frame(paned)
    paned.add(left_frame, weight=1)
    right_frame = ttk.Frame(paned, width=200)
    paned.add(right_frame, weight=0)

    columns = ("Fecha", "Hora", "Mensaje", "Estado")
    tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=15)
    tree.heading("Fecha", text="Fecha")
    tree.heading("Hora", text="Hora")
    tree.heading("Mensaje", text="Mensaje")
    tree.heading("Estado", text="Estado")
    tree.column("Fecha", width=100, anchor="center")
    tree.column("Hora", width=80, anchor="center")
    tree.column("Mensaje", width=300, anchor="w")
    tree.column("Estado", width=80, anchor="center")

    scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # Insertar tareas
    for task in sorted(tasks, key=lambda x: x.get("datetime", x.get("time", "99:99"))):
        if "datetime" in task:
            fecha, hora = task["datetime"].split(" ")
            estado = "✅" if task.get("enabled", True) else "⏸️"
            tree.insert("", tk.END, values=(fecha, hora, task["message"][:40], estado),
                        tags=(str(task.get("id")),))
        elif "time" in task:
            fecha = "Recurrente"
            hora = task["time"]
            estado = "🔄"
            tree.insert("", tk.END, values=(fecha, hora, task["message"][:40], estado),
                        tags=(str(task.get("id")),))

    detail_label = ttk.Label(right_frame, text="Selecciona una tarea\npara ver detalles",
                             font=("Arial", 10), justify=tk.CENTER, foreground="#7f8c8d")
    detail_label.pack(expand=True)

    def on_tree_select(event):
        selection = tree.selection()
        if not selection:
            return
        for widget in right_frame.winfo_children():
            widget.destroy()
        task_id_str = tree.item(selection[0]).get('tags')[0]
        task_id = int(task_id_str)
        task = tasks_by_id.get(task_id)
        if not task:
            return

        detail_frame = ttk.Frame(right_frame, padding="10")
        detail_frame.pack(fill=tk.BOTH, expand=True)
        ttk.Label(detail_frame, text="📋 Detalles", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(detail_frame, text="Mensaje:", font=("Arial", 9, "bold"), anchor=tk.W).pack(fill=tk.X)
        msg_text = tk.Text(detail_frame, height=4, wrap=tk.WORD, font=("Arial", 9))
        msg_text.insert("1.0", task.get("message", ""))
        msg_text.config(state=tk.DISABLED)
        msg_text.pack(fill=tk.X, pady=(0, 10))
        info_text = ""
        if "datetime" in task:
            info_text += f"📅 Fecha: {task['datetime']}\n"
        if "repeat" in task:
            info_text += f"🔄 Repite: {task['repeat']}\n"
        elif "time" in task:
            info_text += f"⏰ Hora: {task['time']}\n"
        if task.get("days_of_week"):
            days = task["days_of_week"]
            info_text += f"📆 Días: {days if days != 'all' else 'todos'}\n"
        if task.get("days_of_month"):
            info_text += f"📅 Días del mes: {task['days_of_month']}\n"
        info_text += f"\n⚡ Estado: {'Activo' if task.get('enabled', True) else 'Inactivo'}"
        ttk.Label(detail_frame, text=info_text, font=("Arial", 9), justify=tk.LEFT).pack(fill=tk.X)

        btn_frame = ttk.Frame(detail_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(btn_frame, text="✅ Completar",
                   command=lambda t=task: _complete_task(t, task_manager, tree, selection, right_frame, tasks_by_id)).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="🔄 Activar/Desactivar",
                   command=lambda t=task: _toggle_task(t, task_manager, tree, selection)).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="🗑️ Eliminar",
                   command=lambda t=task: _delete_task(t, task_manager, tree, selection, right_frame, tasks_by_id, open_windows_dict, main_dialog)).pack(side=tk.RIGHT, padx=2)

    tree.bind("<<TreeviewSelect>>", on_tree_select)

def _complete_task(task, task_manager, tree, selection, right_frame, tasks_by_id):
    if task_manager.complete_task(task.get('id')):
        # Eliminar del treeview
        if selection:
            tree.delete(selection[0])
        # Limpiar detalles
        for widget in right_frame.winfo_children():
            widget.destroy()
        ttk.Label(right_frame, text="Selecciona una tarea\npara ver detalles",
                  font=("Arial", 10), justify=tk.CENTER, foreground="#7f8c8d").pack(expand=True)

def _toggle_task(task, task_manager, tree, selection):
    if task_manager.toggle_task(task.get('id')):
        if selection:
            item = tree.item(selection[0])
            values = list(item['values'])
            estado = "✅" if task.get('enabled', True) else "⏸️"
            values[3] = estado
            tree.item(selection[0], values=values)

def _delete_task(task, task_manager, tree, selection, right_frame, tasks_by_id, open_windows_dict, main_dialog):
    if messagebox.askyesno("Confirmar", "¿Eliminar este recordatorio?"):
        if task_manager.remove_task_by_id(task.get('id')):
            if selection:
                tree.delete(selection[0])
            for widget in right_frame.winfo_children():
                widget.destroy()
            ttk.Label(right_frame, text="Selecciona una tarea\npara ver detalles",
                      font=("Arial", 10), justify=tk.CENTER, foreground="#7f8c8d").pack(expand=True)
            # Actualizar el diccionario de tareas
            # No es necesario recargar todo, simplemente eliminar la tarea del diccionario
            if task.get('id') in tasks_by_id:
                del tasks_by_id[task.get('id')]

def _get_upcoming_tasks(tasks):
    now = datetime.now()
    upcoming = []
    for task in tasks:
        if not task.get("enabled", True):
            continue
        if "datetime" in task:
            try:
                task_time = datetime.strptime(task["datetime"], "%Y-%m-%d %H:%M")
                if 0 < (task_time - now).total_seconds() <= 86400:
                    upcoming.append(task)
            except:
                pass
    return upcoming

def _clear_completed_and_close(task_manager, dialog):
    if task_manager.clear_completed():
        messagebox.showinfo("Limpiar", "Tareas completadas eliminadas.")
        dialog.destroy()

def _close_window(window_id, window, open_windows_dict):
    if window_id in open_windows_dict:
        del open_windows_dict[window_id]
    try:
        window.destroy()
    except:
        pass

# ------------------------------------------------------------
# DIALOGO DE CONFIGURACIÓN
# ------------------------------------------------------------
def show_settings_dialog(parent, config, avatar_window, startup_manager, save_config_callback, open_windows_dict):
    window_id = "show_settings"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        dialog = tk.Toplevel(parent)
        dialog.title("Configuración")
        dialog.geometry("500x650")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        opacity_var = tk.DoubleVar(value=config.get("opacity", 0.8))
        sound_var = tk.BooleanVar(value=config.get("notification_sound", True))
        volume_var = tk.DoubleVar(value=config.get("notification_volume", 0.3))
        mensajes_var = tk.BooleanVar(value=config.get("mensajes_activos", True))
        intervalo_var = tk.IntVar(value=config.get("intervalo_mensajes", 30))
        videos_var = tk.BooleanVar(value=config.get("videos_activos", True))
        video_interval_var = tk.IntVar(value=config.get("video_interval", 60))
        startup_var = tk.BooleanVar(value=config.get("run_on_startup", False))
        level_notif_var = tk.BooleanVar(value=config.get("show_level_notifications", True))
        auto_save_var = tk.BooleanVar(value=config.get("auto_save", True))
        auto_save_interval_var = tk.IntVar(value=config.get("auto_save_interval", 300))

        ttk.Label(main_frame, text="Opacidad del avatar:").pack(anchor=tk.W, pady=(0, 5))
        opacity_scale = ttk.Scale(main_frame, from_=0.1, to=1.0, variable=opacity_var, orient=tk.HORIZONTAL)
        opacity_scale.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(main_frame, textvariable=tk.StringVar(value=f"{opacity_var.get():.1f}")).pack(anchor=tk.W)

        sound_frame = ttk.Frame(main_frame)
        sound_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(sound_frame, text="Sonido de notificación", variable=sound_var).pack(side=tk.LEFT)
        ttk.Label(main_frame, text="Volumen:").pack(anchor=tk.W, pady=(0, 5))
        volume_scale = ttk.Scale(main_frame, from_=0.0, to=1.0, variable=volume_var, orient=tk.HORIZONTAL)
        volume_scale.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(main_frame, textvariable=tk.StringVar(value=f"{volume_var.get():.1f}")).pack(anchor=tk.W)

        mensajes_frame = ttk.Frame(main_frame)
        mensajes_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(mensajes_frame, text="Mensajes programados", variable=mensajes_var).pack(side=tk.LEFT)
        ttk.Label(main_frame, text="Intervalo entre mensajes (minutos):").pack(anchor=tk.W, pady=(0, 5))
        intervalo_spin = ttk.Spinbox(main_frame, from_=5, to=120, textvariable=intervalo_var, width=10)
        intervalo_spin.pack(anchor=tk.W, pady=(0, 10))

        videos_frame = ttk.Frame(main_frame)
        videos_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(videos_frame, text="Videos de comportamiento", variable=videos_var).pack(side=tk.LEFT)
        ttk.Label(main_frame, text="Intervalo entre videos (segundos):").pack(anchor=tk.W, pady=(0, 5))
        video_interval_spin = ttk.Spinbox(main_frame, from_=10, to=300, textvariable=video_interval_var, width=10)
        video_interval_spin.pack(anchor=tk.W, pady=(0, 10))

        startup_frame = ttk.Frame(main_frame)
        startup_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(startup_frame, text="Ejecutar al iniciar Windows", variable=startup_var).pack(side=tk.LEFT)

        level_frame = ttk.Frame(main_frame)
        level_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(level_frame, text="Mostrar notificaciones de nivel", variable=level_notif_var).pack(side=tk.LEFT)

        auto_save_frame = ttk.Frame(main_frame)
        auto_save_frame.pack(fill=tk.X, pady=5)
        ttk.Checkbutton(auto_save_frame, text="Auto-guardado automático", variable=auto_save_var).pack(side=tk.LEFT)
        ttk.Label(main_frame, text="Intervalo auto-guardado (segundos):").pack(anchor=tk.W, pady=(0, 5))
        auto_save_interval_spin = ttk.Spinbox(main_frame, from_=60, to=1800, textvariable=auto_save_interval_var, width=10)
        auto_save_interval_spin.pack(anchor=tk.W, pady=(0, 10))

        def aplicar():
            config["opacity"] = opacity_var.get()
            config["notification_sound"] = sound_var.get()
            config["notification_volume"] = volume_var.get()
            config["mensajes_activos"] = mensajes_var.get()
            config["intervalo_mensajes"] = intervalo_var.get()
            config["videos_activos"] = videos_var.get()
            config["video_interval"] = video_interval_var.get()
            config["run_on_startup"] = startup_var.get()
            config["show_level_notifications"] = level_notif_var.get()
            config["auto_save"] = auto_save_var.get()
            config["auto_save_interval"] = auto_save_interval_var.get()

            if avatar_window:
                try:
                    avatar_window.set_opacity(opacity_var.get())
                except AttributeError:
                    # Si no existe el método, intentamos directamente
                    try:
                        avatar_window.window.attributes('-alpha', opacity_var.get())
                    except:
                        pass
            
            if startup_manager:
                if startup_var.get():
                    startup_manager.enable()
                else:
                    startup_manager.disable()
            save_config_callback()
            messagebox.showinfo("Configuración", "Configuración guardada.", parent=dialog)
            dialog.destroy()
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=20)
        ttk.Button(buttons_frame, text="💾 Aplicar", command=aplicar).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="❌ Cancelar", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error en diálogo de configuración: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]

# ------------------------------------------------------------
# DIALOGO ACERCA DE
# ------------------------------------------------------------
def show_about_dialog(parent, app_name, version, level_system, diary_system, mission_system, data_dir, is_portable, open_windows_dict):
    window_id = "show_about"
    if window_id in open_windows_dict:
        try:
            open_windows_dict[window_id].focus_force()
            open_windows_dict[window_id].lift()
            return
        except:
            del open_windows_dict[window_id]

    try:
        stats = level_system.get_statistics()
        diary_stats = {}
        if hasattr(diary_system, 'get_statistics'):
            diary_stats = diary_system.get_statistics()
        else:
            diary_stats = {"diary": {"total_entries": 0, "word_count": 0, "themes_covered": 0, "emotional_tone": "neutral", "last_entry": ""}}
        mission_stats = {}
        if mission_system:
            mission_stats = mission_system.get_statistics()

        dialog = tk.Toplevel(parent)
        dialog.title(f"Acerca de {app_name}")
        dialog.geometry("600x500")
        open_windows_dict[window_id] = dialog
        dialog.attributes('-topmost', True)
        dialog.focus_force()
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        logo_frame = ttk.Frame(main_frame)
        logo_frame.pack(pady=(0, 20))
        ttk.Label(logo_frame, text="👩‍💻", font=("Arial", 30)).pack()
        ttk.Label(logo_frame, text=app_name, font=("Arial", 18, "bold")).pack()
        ttk.Label(logo_frame, text=f"Versión {version}").pack()
        ttk.Label(logo_frame, text="✅ Modo Portable Activado" if is_portable else "🔧 Modo Desarrollo").pack()

        info_frame = ttk.LabelFrame(main_frame, text="📊 Estado del Sistema")
        info_frame.pack(fill=tk.X, pady=(0, 15))
        info_content = ttk.Frame(info_frame)
        info_content.pack(fill=tk.X, padx=10, pady=10)

        rows = [
            ("Nivel actual:", f"{stats.get('level', 1)} - {stats.get('title', 'Ania Principiante')}"),
            ("Experiencia total:", f"{stats.get('total_experience', 0):,} XP"),
            ("Racha actual:", f"{stats.get('streak_days', 0)} días consecutivos"),
            ("Entradas en diario:", f"{diary_stats.get('diary', {}).get('total_entries', 0)}"),
            ("Palabras en diario:", f"{diary_stats.get('diary', {}).get('word_count', 0):,}"),
            ("Datos guardados en:", str(data_dir)),
            ("Modo:", "Portable ✅" if is_portable else "Desarrollo")
        ]
        if mission_stats and 'missions' in mission_stats:
            mission_data = mission_stats['missions']
            rows.append(("Misiones completadas:", f"{mission_data.get('total_completed', 0)}"))
        if 'mood' in mission_stats:
            mood_data = mission_stats['mood']
            rows.append(("Estado de ánimo:", f"{mood_data.get('current', 'feliz').capitalize()}"))
        for label, value in rows:
            row_frame = ttk.Frame(info_content)
            row_frame.pack(fill=tk.X, pady=2)
            ttk.Label(row_frame, text=label, width=20, anchor=tk.W).pack(side=tk.LEFT)
            ttk.Label(row_frame, text=value, anchor=tk.W).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tech_frame = ttk.LabelFrame(main_frame, text="⚙️ Información Técnica")
        tech_frame.pack(fill=tk.X, pady=(0, 15))
        tech_content = ttk.Frame(tech_frame)
        tech_content.pack(fill=tk.X, padx=10, pady=10)
        tech_info = [
            ("Creado por:", "Carlos Andres Lorenzo Marro"),
            ("Soporte:", "klorenzo29@nauta.cu"),
            ("2025-2026", "Todos los derechos reservados"),
            ("Python:", "3.8+"),
            ("Plataforma:", "Windows")
        ]
        for label, value in tech_info:
            row_frame = ttk.Frame(tech_content)
            row_frame.pack(fill=tk.X, pady=2)
            ttk.Label(row_frame, text=label, width=20, anchor=tk.W).pack(side=tk.LEFT)
            ttk.Label(row_frame, text=value, anchor=tk.W).pack(side=tk.LEFT, fill=tk.X, expand=True)

        credits_frame = ttk.LabelFrame(main_frame, text="✨ Características")
        credits_frame.pack(fill=tk.X)
        credits_content = ttk.Frame(credits_frame)
        credits_content.pack(fill=tk.X, padx=10, pady=10)
        ttk.Label(credits_content, text="Asistente Ania Portable v3.0\n\n✅ Características implementadas:\n"
                 "• Sistema portable: datos guardados en carpeta 'data'\n"
                 "• Recordatorios con repetición avanzada\n"
                 "• Sistema de niveles y experiencia persistente\n"
                 "• Diario automático con reflexiones\n"
                 "• Chat inteligente con personalidad Ania\n"
                 "• Videos de comportamiento del avatar\n"
                 "• ✅ NUEVO: Sistema de misiones y logros\n"
                 "• ✅ NUEVO: Estados de ánimo dinámicos\n"
                 "• ✅ NUEVO: Eventos especiales temporales\n"
                 "• Personalización completa\n"
                 "• Estadísticas detalladas",
                 justify=tk.LEFT).pack()

        def on_closing():
            if window_id in open_windows_dict:
                del open_windows_dict[window_id]
            try:
                dialog.destroy()
            except:
                pass
        ttk.Button(main_frame, text="✨ Cerrar", command=on_closing, width=20).pack(pady=10)
        dialog.protocol("WM_DELETE_WINDOW", on_closing)

    except Exception as e:
        print(f"Error en diálogo Acerca de: {e}")
        traceback.print_exc()
        if window_id in open_windows_dict:
            del open_windows_dict[window_id]