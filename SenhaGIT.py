import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QFrame, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget
)


def caminho_env() -> Path:
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) / "bankDEV" / "Dados" if appdata else Path.home() / ".bankDEV" / "Dados"
    return base / ".env"


def salvar_token(campo, status, janela):
    token = campo.text().strip()
    if not token or "\n" in token or "\r" in token:
        QMessageBox.warning(janela, "Token inválido", "Digite um token válido em uma única linha.")
        return

    arquivo = caminho_env()
    try:
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        linhas = arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []
        chave = "BANKDEV_GITHUB_TOKEN"
        nova_linha = f"{chave}={token}"
        resultado = []
        encontrou = False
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
        campo.clear()
        status.setText("Token salvo com sucesso neste computador.")
        QMessageBox.information(janela, "bankDEV", f"Token salvo em:\n{arquivo}")
    except OSError as erro:
        QMessageBox.critical(janela, "Erro ao salvar", str(erro))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("SenhaGIT • bankDEV")
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget { background: #0c1424; color: #e8eef8; font-family: 'Segoe UI'; }
        QFrame { background: #172944; border: 1px solid #263e60; border-radius: 14px; }
        QLineEdit { background: #0f1d32; border: 1px solid #345071; border-radius: 7px; padding: 11px; }
        QPushButton { background: #1e5c9e; border: 0; border-radius: 8px; padding: 12px; font-weight: bold; }
        QPushButton:hover { background: #286fb9; }
    """)
    janela = QWidget()
    janela.setWindowTitle("SenhaGIT • bankDEV")
    janela.setFixedSize(460, 300)
    outer = QVBoxLayout(janela)
    cartao = QFrame()
    layout = QVBoxLayout(cartao)
    layout.setContentsMargins(25, 22, 25, 22)
    titulo = QLabel("bankDEV")
    titulo.setStyleSheet("font-size: 25pt; font-weight: 800;")
    subtitulo = QLabel("CONFIGURAÇÃO DO GITHUB")
    subtitulo.setStyleSheet("color: #8fa9c9; font-weight: bold;")
    layout.addWidget(titulo)
    layout.addWidget(subtitulo)
    layout.addSpacing(12)
    layout.addWidget(QLabel("Token de acesso pessoal"))
    campo = QLineEdit()
    campo.setEchoMode(QLineEdit.Password)
    campo.setPlaceholderText("ghp_…")
    layout.addWidget(campo)
    status = QLabel("O token fica salvo somente neste computador.")
    status.setStyleSheet("color: #8fa9c9;")
    botao = QPushButton("Salvar token")
    botao.clicked.connect(lambda: salvar_token(campo, status, janela))
    layout.addWidget(botao)
    layout.addWidget(status)
    outer.addWidget(cartao)
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
