# backup_script.py
import shutil
from pathlib import Path
from datetime import datetime
backup_dir = Path("backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
backup_dir.mkdir(exist_ok=True)
# Copiar archivos importantes
files_to_backup = [
    "data/ania_evolution.json",
    "data/ania_diary.json",
    "data/config.json",
    "data/tasks.json"
]
for file in files_to_backup:
    if Path(file).exists():
        shutil.copy2(file, backup_dir / Path(file).name)
        print(f"📂 Respaldo de {file} creado")
print(f"✅ Respaldo completo en: {backup_dir}")