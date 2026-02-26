from pathlib import Path
from datetime import datetime
import shutil
import tkinter as tk
from tkinter import messagebox, simpledialog

EXCLUDE_NAMES = {"_inspeccion", "_patched_variants"}
EXCLUDE_PREFIXES = ("_",)

def get_game_save_dir() -> Path:
    return Path.home() / "AppData" / "LocalLow" / "semiwork" / "Repo" / "saves"

def should_copy(name: str) -> bool:
    if name in EXCLUDE_NAMES:
        return False
    if name.startswith(EXCLUDE_PREFIXES):
        return False
    if name.lower().endswith(".txt"):
        return False
    return True

def list_backup_dirs(backups_root: Path) -> list[Path]:
    if not backups_root.exists():
        return []
    dirs = [p for p in backups_root.iterdir() if p.is_dir()]
    # Ordenar por más reciente primero
    dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return dirs

def copy_backup_to_game(backup_dir: Path, game_save_dir: Path):
    game_save_dir.parent.mkdir(parents=True, exist_ok=True)

    if game_save_dir.exists():
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        prev_dir = game_save_dir.parent / f"saves_BEFORE_RESTORE_{stamp}"
        if prev_dir.exists():
            prev_dir = game_save_dir.parent / f"saves_BEFORE_RESTORE_{stamp}_2"
        shutil.move(str(game_save_dir), str(prev_dir))

    game_save_dir.mkdir(parents=True, exist_ok=True)

    for item in backup_dir.iterdir():
        if not should_copy(item.name):
            continue

        dest = game_save_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(item, dest)

def main():
    root = tk.Tk()
    root.withdraw()

    script_dir = Path(__file__).resolve().parent
    backups_root = script_dir / "backups"
    game_save_dir = get_game_save_dir()

    backups = list_backup_dirs(backups_root)
    if not backups:
        messagebox.showerror(
            "No hay backups",
            "No encontré ningún backup.\n\n"
            f"Busqué aquí:\n{backups_root}\n\n"
            "Asegúrate de que exista la carpeta 'backups' junto al script y que tenga carpetas de backup dentro."
        )
        return


    lines = []
    for i, p in enumerate(backups, start=1):
        dt = datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{i}) {p.name}   (modificado: {dt})")
    menu = "\n".join(lines)

    choice = simpledialog.askinteger(
        "Elegir backup",
        "Elige el número del backup que quieres restaurar:\n\n" + menu,
        minvalue=1,
        maxvalue=len(backups)
    )
    if choice is None:
        return

    selected = backups[choice - 1]

    if not messagebox.askyesno(
        "Confirmar",
        "¿Seguro que quieres restaurar este backup?\n\n"
        f"{selected}\n\n"
        "Se hará una copia de seguridad de la carpeta actual de 'saves' antes de reemplazarla."
    ):
        return

    try:
        copy_backup_to_game(selected, game_save_dir)
    except PermissionError as e:
        messagebox.showerror(
            "Error de permisos",
            "No pude restaurar porque Windows negó permisos.\n\n"
            "Cierra el juego (y si puedes Steam) y vuelve a ejecutar.\n\n"
            f"Detalle:\n{e}"
        )
        return
    except Exception as e:
        messagebox.showerror(
            "Error",
            f"Ocurrió un error inesperado al restaurar.\n\nDetalle:\n{e}"
        )
        return

    messagebox.showinfo(
        "Restauración lista ✅",
        "Se restauró el backup seleccionado con éxito.\n\n"
        f"Backup usado:\n{selected}\n\n"
        f"Restaurado en:\n{game_save_dir}"
    )

if __name__ == "__main__":
    main()