import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import venv

ROOT = Path(__file__).resolve().parent
APP_DIR = ROOT / "App"
JAVA_DIR = APP_DIR / "Java"
PYTHON_DIR = APP_DIR / "Python"
CONFIG_DIR = ROOT / "Config"
SISTEMA_DIR = ROOT / "Sistema"
REQ = CONFIG_DIR / "requirements.txt"
JAVA_SOURCE = JAVA_DIR / "Main.java"
VENV_DIR = SISTEMA_DIR / "ambiente"
LOG_DIR = SISTEMA_DIR / "logs"


def python_venv():
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


class Launcher:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("bankDEV - Inicializador")
        self.root.geometry("440x190")
        self.root.resizable(False, False)

        tk.Label(self.root, text="bankDEV", font=("Segoe UI", 20, "bold")).pack(pady=(18, 4))
        self.status = tk.Label(self.root, text="Preparando o aplicativo...", font=("Segoe UI", 10))
        self.status.pack(pady=5)
        self.details = tk.Label(self.root, text="A primeira inicializacao pode demorar um pouco.",
                                wraplength=400, justify="center")
        self.details.pack(pady=5)
        self.progress = tk.Label(self.root, text="Aguarde...", fg="#555")
        self.progress.pack(pady=8)

        self.root.after(150, self.start_setup)
        self.root.mainloop()

    def update(self, status, details=""):
        self.status.config(text=status)
        if details:
            self.details.config(text=details)
        self.root.update_idletasks()

    def run(self, command, **kwargs):
        return subprocess.run(command, check=True, text=True, **kwargs)

    def start_setup(self):
        threading.Thread(target=self.setup, daemon=True).start()

    def setup(self):
        try:
            self.root.after(0, lambda: self.update("Verificando Python..."))
            if not REQ.exists():
                raise RuntimeError("Nao encontrei Config/requirements.txt.")

            if not VENV_DIR.exists():
                self.root.after(0, lambda: self.update("Criando ambiente do aplicativo..."))
                venv.EnvBuilder(with_pip=True).create(VENV_DIR)

            py = python_venv()
            if not py.exists():
                raise RuntimeError("Nao consegui preparar o ambiente Python.")

            check = subprocess.run(
                [str(py), "-c", "import requests, dotenv"],
                capture_output=True, text=True
            )
            if check.returncode != 0:
                self.root.after(0, lambda: self.update("Instalando dependencias..."))
                self.run(
                    [str(py), "-m", "pip", "install", "-r", str(REQ)],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT
                )

            if not JAVA_SOURCE.exists():
                raise RuntimeError("Nao encontrei App/Java/Main.java.")

            class_file = JAVA_DIR / "Main.class"
            javac = shutil.which("javac")
            precisa_compilar = (
                not class_file.exists()
                or class_file.stat().st_mtime < JAVA_SOURCE.stat().st_mtime
            )

            if precisa_compilar:
                if not javac:
                    raise RuntimeError(
                        "O Java JDK nao foi encontrado. Instale um JDK (que inclui javac) e abra o bankDEV novamente."
                    )
                self.root.after(0, lambda: self.update("Preparando a interface Java..."))
                self.run([javac, "-encoding", "UTF-8", "-d", str(JAVA_DIR), str(JAVA_SOURCE)],
                         cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

            java = shutil.which("javaw") if os.name == "nt" else shutil.which("java")
            if not java:
                java = shutil.which("java")
            if not java:
                raise RuntimeError("O Java nao foi encontrado. Instale um JRE ou JDK.")

            self.root.after(0, lambda: self.update("Abrindo o bankDEV...", "Tudo pronto."))
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            arquivo_log = (LOG_DIR / "bankDEV.log").open("a", encoding="utf-8")
            subprocess.Popen(
                [java, "-cp", str(JAVA_DIR), "Main"],
                cwd=str(ROOT),
                stdin=subprocess.DEVNULL,
                stdout=arquivo_log,
                stderr=subprocess.STDOUT,
                creationflags=(getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0)
            )
            self.root.after(0, self.root.destroy)

        except subprocess.CalledProcessError as exc:
            detalhe = exc.stdout or str(exc)
            message = "Falha ao preparar o bankDEV:\\n" + str(detalhe)
            self.root.after(0, lambda: self.show_error(message))
        except Exception as exc:
            message = str(exc)
            self.root.after(0, lambda: self.show_error(message))

    def show_error(self, message):
        self.root.destroy()
        error_root = tk.Tk()
        error_root.withdraw()
        messagebox.showerror("Nao foi possivel abrir o bankDEV", message)
        error_root.destroy()


def main():
    Launcher()


if __name__ == "__main__":
    main()
