import os
import tkinter as tk
from pathlib import Path
from tkinter import messagebox


def caminho_env() -> Path:
    """Usa o mesmo diretório de dados da versão instalada do bankDEV."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = Path(appdata) / "bankDEV" / "Dados"
    else:
        base = Path.home() / ".bankDEV" / "Dados"
    return base / ".env"


def salvar_token():
    token = campo_token.get().strip()

    if not token:
        messagebox.showwarning("Atenção", "Digite seu token do GitHub.", parent=janela)
        campo_token.focus_set()
        return

    if "\n" in token or "\r" in token:
        messagebox.showwarning("Token inválido", "O token deve ocupar apenas uma linha.", parent=janela)
        return

    arquivo = caminho_env()

    try:
        arquivo.parent.mkdir(parents=True, exist_ok=True)

        # Preserva outras configurações que já existam no .env.
        linhas = arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []
        chave = "BANKDEV_GITHUB_TOKEN"
        nova_linha = f"{chave}={token}"
        encontrou = False
        resultado = []

        for linha in linhas:
            if linha.strip().startswith(chave + "="):
                if not encontrou:
                    resultado.append(nova_linha)
                    encontrou = True
            else:
                resultado.append(linha)

        if not encontrou:
            resultado.append(nova_linha)

        arquivo.write_text("\n".join(resultado).rstrip() + "\n", encoding="utf-8")

        campo_token.delete(0, tk.END)
        status.config(text="Token salvo com sucesso!", fg="#39b980")
        messagebox.showinfo(
            "bankDEV",
            f"Token salvo localmente em:\n{arquivo}",
            parent=janela
        )

    except OSError as erro:
        messagebox.showerror("Erro ao salvar", str(erro), parent=janela)


janela = tk.Tk()
janela.title("SenhaGIT • bankDEV")
janela.geometry("460x290")
janela.resizable(False, False)
janela.configure(bg="#0f1d32")

cartao = tk.Frame(janela, bg="#172944", padx=28, pady=24)
cartao.pack(fill="both", expand=True, padx=18, pady=18)

tk.Label(
    cartao, text="bankDEV", bg="#172944", fg="#ffffff",
    font=("Segoe UI", 23, "bold")
).pack(anchor="w")

tk.Label(
    cartao, text="CONFIGURAÇÃO DO GITHUB", bg="#172944", fg="#8fa9c9",
    font=("Segoe UI", 9, "bold")
).pack(anchor="w", pady=(0, 18))

tk.Label(
    cartao, text="Token de acesso pessoal", bg="#172944", fg="#e8eef8",
    font=("Segoe UI", 10)
).pack(anchor="w")

campo_token = tk.Entry(
    cartao, show="•", font=("Segoe UI", 11),
    relief="flat", bg="#0f1d32", fg="#ffffff",
    insertbackground="#ffffff"
)
campo_token.pack(fill="x", ipady=10, pady=(7, 14))
campo_token.focus_set()

tk.Button(
    cartao, text="Salvar token", command=salvar_token,
    bg="#1e5c9e", fg="#ffffff", activebackground="#286fb9",
    activeforeground="#ffffff", relief="flat",
    font=("Segoe UI", 10, "bold"), cursor="hand2"
).pack(fill="x", ipady=8)

status = tk.Label(
    cartao, text="O token fica salvo somente neste computador.",
    bg="#172944", fg="#8fa9c9", font=("Segoe UI", 8)
)
status.pack(anchor="w", pady=(13, 0))

janela.mainloop()
