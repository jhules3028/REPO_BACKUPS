from pathlib import Path
from datetime import datetime
import shutil
import tkinter as tk
from tkinter import messagebox


EXCLUDE_NAMES = {
    "_inspeccion",
    "_patched_variants",
}
EXCLUDE_PREFIXES = ("_",)  # cualquier carpeta/archivo que empiece con "_"


def get_game_save_dir() -> Path:
    # Ruta típica en Windows (R.E.P.O.)
    return Path.home() / "AppData" / "LocalLow" / "semiwork" / "Repo" / "saves"


def find_latest_backup_dir(backups_root: Path) -> Path | None:
    if not backups_root.exists():
        return None

    candidates = [p for p in backups_root.iterdir() if p.is_dir()]
    if not candidates:
        return None

    # El más reciente por fecha de modificación
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]


def should_copy(name: str) -> bool:
    if name in EXCLUDE_NAMES:
        return False
    if name.startswith(EXCLUDE_PREFIXES):
        return False
    # también evitamos reportes de texto que no son parte del save
    if name.lower().endswith(".txt"):
        return False
    return True


def copy_backup_to_game(backup_dir: Path, game_save_dir: Path):
    game_save_dir.parent.mkdir(parents=True, exist_ok=True)

    # Si ya existe la carpeta saves, la movemos para no perder nada
    if game_save_dir.exists():
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        prev_dir = game_save_dir.parent / f"saves_BEFORE_RESTORE_{stamp}"
        # Si ya existiera por alguna razón, le agregamos sufijo
        if prev_dir.exists():
            prev_dir = game_save_dir.parent / f"saves_BEFORE_RESTORE_{stamp}_2"
        shutil.move(str(game_save_dir), str(prev_dir))

    # Creamos de nuevo saves y copiamos el backup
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

    latest = find_latest_backup_dir(backups_root)
    if latest is None:
        messagebox.showerror(
            "No hay backups",
            "No encontré ningún backup.\n\n"
            f"Busqué aquí:\n{backups_root}\n\n"
            "Asegúrate de que exista la carpeta 'backups' junto al script y que tenga carpetas de backup dentro."
        )
        return

    # Restaurar
    try:
        copy_backup_to_game(latest, game_save_dir)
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
        "Se restauró el último backup con éxito.\n\n"
        f"Backup usado:\n{latest}\n\n"
        f"Restaurado en:\n{game_save_dir}\n\n"
        "Tip: si Steam Cloud te pregunta, elige conservar el guardado local (este)."
    )


if __name__ == "__main__":
    main()