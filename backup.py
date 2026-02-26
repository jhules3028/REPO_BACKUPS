import shutil
from pathlib import Path
from datetime import datetime
import getpass
import sys

def main():

    script_dir = Path(__file__).resolve().parent


    backups_dir = script_dir / "backups"
    backups_dir.mkdir(parents=True, exist_ok=True)


    username = getpass.getuser()


    src = Path.home() / "AppData" / "LocalLow" / "semiwork" / "Repo" / "saves"

    if not src.exists():
        print("❌ No encontré la carpeta de guardados.")
        print(f"Busqué aquí:\n  {src}")
        print("\nAsegúrate de haber jugado al menos una vez para que se creen los saves.")
        input("\nPresiona Enter para cerrar...")
        sys.exit(1)


    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dest = backups_dir / f"repo_saves_{username}_{timestamp}"

    try:

        shutil.copytree(src, dest, copy_function=shutil.copy2)
        print("✅ Backup completado con éxito.")
        print(f"Origen:  {src}")
        print(f"Destino: {dest}")
    except FileExistsError:
        print("⚠️ Ya existe un backup con ese nombre (raro, pero puede pasar).")
        print(f"Destino: {dest}")
    except PermissionError as e:
        print("❌ Error de permisos al copiar.")
        print("Cierra el juego y vuelve a intentarlo.")
        print(f"Detalle: {e}")
    except Exception as e:
        print("❌ Ocurrió un error inesperado.")
        print(f"Detalle: {e}")

    input("\nPresiona Enter para cerrar...")

if __name__ == "__main__":
    main()