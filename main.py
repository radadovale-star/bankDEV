import os
import sys
from pathlib import Path

# Dados persistentes fora do executável one-file do PyInstaller.
if getattr(sys, "frozen", False):
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) / "bankDEV" / "Dados" if appdata else Path.home() / ".bankDEV" / "Dados"
    os.environ["BANKDEV_DATA_DIR"] = str(base)

from App.Python.app import main

if __name__ == "__main__":
    main()
