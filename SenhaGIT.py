
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

# Localiza a pasta do projeto
PROJETO = Path(__file__).resolve().parent
PASTA_DADOS = PROJETO / "Dados"
ARQUIVO_ENV = PASTA_DADOS / ".env"


def salvar_token():
    token = campo_token.get().strip()

    if not token:
        messagebox.showwarning("Atenção", "Digite seu token!")
        return

    try:
        PASTA_DADOS.mkdir(parents=True, exist_ok=True)

        ARQUIVO_ENV.write_text(
            f"BANKDEV_GITHUB_TOKEN={token}\n",
            encoding="utf-8"
        )

        messagebox.showinfo(
            "Sucesso",
            "Token salvo em Dados/.env!"
        )

        campo_token.delete(0, tk.END)

    except OSError as erro:
        messagebox.showerror("Erro", str(erro))


janela = tk.Tk()
janela.title("bankDEV - Configurar token")
janela.geometry("400x190")
janela.resizable(False, False)

tk.Label(
    janela,
    text="bankDEV",
    font=("Segoe UI", 20, "bold")
).pack(pady=(15, 5))

tk.Label(
    janela,
    text="Digite seu token do GitHub:"
).pack()

campo_token = tk.Entry(
    janela,
    width=42,
    show="*"
)
campo_token.pack(pady=10)

tk.Button(
    janela,
    text="Salvar token",
    command=salvar_token
).pack()

tk.Label(
    janela,
    text="O token será salvo localmente em Dados/.env",
    font=("Segoe UI", 8)
).pack(pady=10)

janela.mainloop()
