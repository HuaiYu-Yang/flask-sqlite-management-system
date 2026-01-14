from autostartd import set_autostart, remove_autostart, list_autostart
from pathlib import Path
import sys

TASK_NAME = "flask-sqlite-management-system"


def main():
    base_dir = Path(__file__).resolve().parent.parent
    script_path = str(base_dir / "app.py")

    if "--remove" in sys.argv:
        remove_autostart(TASK_NAME)
        print(list_autostart(TASK_NAME))
        return

    # On Linux, provide sudo_password to avoid interactive prompts
    # Example: set_autostart(TASK_NAME, script_path, overwrite=True, sudo_password="your_sudo_password")
    set_autostart(TASK_NAME, script_path, overwrite=True)
    print(list_autostart(TASK_NAME))


if __name__ == "__main__":
    main()
