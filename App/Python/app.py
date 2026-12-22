from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QFormLayout, QFrame,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget
)

from . import Src as banco


APP_NAME = "bankDEV"
STYLE = """
QWidget { background: #0c1424; color: #e8eef8; font-family: 'Segoe UI'; font-size: 10pt; }
QFrame#card { background: #172944; border: 1px solid #263e60; border-radius: 16px; }
QLabel#brand { font-size: 27pt; font-weight: 800; color: #ffffff; }
QLabel#muted { color: #91a8c7; }
QLabel#balance { font-size: 29pt; font-weight: 800; color: white; }
QLineEdit { background: #0f1d32; border: 1px solid #345071; border-radius: 8px; padding: 11px; color: white; }
QLineEdit:focus { border: 1px solid #4b9bea; }
QPushButton { background: #205ba6; color: white; border: 0; border-radius: 9px; padding: 12px 16px; font-weight: 700; }
QPushButton:hover { background: #2b70c2; }
QPushButton#secondary { background: #293c58; }
QPushButton#secondary:hover { background: #354f73; }
QPushButton#deposit { background: #1c7d68; }
QPushButton#withdraw { background: #964b53; }
QPushButton#pix { background: #1f70c4; }
"""


class ValueDialog(QDialog):
    def __init__(self, title: str, fields: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(350)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.inputs = {}
        for key, label in fields:
            field = QLineEdit()
            field.setPlaceholderText(label)
            form.addRow(label, field)
            self.inputs[key] = field
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def values(self):
        return {key: field.text().strip() for key, field in self.inputs.items()}


class BankWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("bankDEV")
        self.setMinimumSize(480, 560)
        self.resize(540, 620)
        self.usuario = None
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.login_page = self.make_login()
        self.register_page = self.make_register()
        self.dashboard_page = self.make_dashboard()
        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.register_page)
        self.stack.addWidget(self.dashboard_page)
        self.stack.setCurrentWidget(self.login_page)

        ok, message = banco.atualizar_dados_remotos()
        if not ok:
            QMessageBox.warning(self, APP_NAME, message)

    def page_card(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.addStretch()
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(14)
        outer.addWidget(card)
        outer.addStretch()
        return page, card_layout

    def heading(self, layout, title, subtitle):
        brand = QLabel(title)
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignCenter)
        sub = QLabel(subtitle)
        sub.setObjectName("muted")
        sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(brand)
        layout.addWidget(sub)

    def make_login(self):
        page, layout = self.page_card()
        self.heading(layout, "bankDEV", "Entre na sua conta de demonstração")
        self.login_name = QLineEdit()
        self.login_name.setPlaceholderText("Nome de usuário")
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Senha")
        self.login_password.setEchoMode(QLineEdit.Password)
        layout.addSpacing(10)
        layout.addWidget(self.login_name)
        layout.addWidget(self.login_password)
        enter = QPushButton("Entrar")
        enter.clicked.connect(self.login)
        create = QPushButton("Criar conta")
        create.setObjectName("secondary")
        create.clicked.connect(lambda: self.stack.setCurrentWidget(self.register_page))
        layout.addWidget(enter)
        layout.addWidget(create)
        return page

    def make_register(self):
        page, layout = self.page_card()
        self.heading(layout, "Criar conta", "Seus dados ficam neste computador e no servidor configurado")
        self.register_name = QLineEdit()
        self.register_name.setPlaceholderText("Nome de usuário")
        self.register_password = QLineEdit()
        self.register_password.setPlaceholderText("Senha (mínimo 8 caracteres)")
        self.register_password.setEchoMode(QLineEdit.Password)
        layout.addSpacing(10)
        layout.addWidget(self.register_name)
        layout.addWidget(self.register_password)
        create = QPushButton("Cadastrar")
        create.clicked.connect(self.register)
        back = QPushButton("Voltar")
        back.setObjectName("secondary")
        back.clicked.connect(lambda: self.stack.setCurrentWidget(self.login_page))
        layout.addWidget(create)
        layout.addWidget(back)
        return page

    def make_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        header = QHBoxLayout()
        title = QLabel("bankDEV")
        title.setStyleSheet("font-size: 23pt; font-weight: 800;")
        self.greeting = QLabel("Olá!")
        self.greeting.setObjectName("muted")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.greeting)
        layout.addLayout(header)
        layout.addSpacing(22)

        balance_card = QFrame()
        balance_card.setObjectName("card")
        balance_card.setStyleSheet("QFrame#card { background: #205ba6; border: 1px solid #417dc4; }")
        balance_layout = QVBoxLayout(balance_card)
        label = QLabel("SALDO DISPONÍVEL")
        label.setStyleSheet("font-weight: 800; color: #d3e4fa;")
        self.balance_label = QLabel("R$ 0,00")
        self.balance_label.setObjectName("balance")
        note = QLabel("Saldo da sua conta de demonstração")
        note.setStyleSheet("color: #d3e4fa;")
        balance_layout.addWidget(label)
        balance_layout.addWidget(self.balance_label)
        balance_layout.addWidget(note)
        layout.addWidget(balance_card)
        layout.addSpacing(22)

        actions_title = QLabel("AÇÕES RÁPIDAS")
        actions_title.setStyleSheet("font-weight: 800;")
        layout.addWidget(actions_title)
        for text, name, callback in [
            ("PIX", "pix", self.pix),
            ("Depositar", "deposit", self.deposit),
            ("Sacar", "withdraw", self.withdraw),
            ("Atualizar saldo", "secondary", self.refresh_balance),
        ]:
            button = QPushButton(text)
            button.setObjectName(name)
            button.clicked.connect(callback)
            layout.addWidget(button)
        layout.addStretch()
        footer = QHBoxLayout()
        footer.addWidget(QLabel("Ambiente de simulação"))
        footer.addStretch()
        logout = QPushButton("Sair da conta")
        logout.setObjectName("secondary")
        logout.clicked.connect(self.logout)
        footer.addWidget(logout)
        layout.addLayout(footer)
        return page

    def show_result(self, ok, message):
        if ok:
            QMessageBox.information(self, APP_NAME, message)
        else:
            QMessageBox.warning(self, APP_NAME, message)

    def login(self):
        name = self.login_name.text().strip()
        password = self.login_password.text()
        user = banco.autenticar_usuario(name, password)
        self.login_password.clear()
        if user is None:
            QMessageBox.warning(self, APP_NAME, "Usuário ou senha incorretos.")
            return
        self.usuario = user
        self.greeting.setText(f"Olá, {user['nome']}!")
        self.refresh_balance()
        self.stack.setCurrentWidget(self.dashboard_page)

    def register(self):
        ok, message, _user = banco.cadastrar_usuario(
            self.register_name.text(), self.register_password.text()
        )
        self.register_password.clear()
        if ok:
            message = f"{message} {banco.mensagem_pos_operacao()}"
        self.show_result(ok, message)
        if ok:
            self.register_name.clear()
            self.stack.setCurrentWidget(self.login_page)

    def refresh_balance(self):
        if not self.usuario:
            return
        balance = banco.consultar_saldo(self.usuario["id"])
        if balance is None:
            QMessageBox.warning(self, APP_NAME, "Conta não encontrada.")
            return
        self.balance_label.setText(banco.formatar_saldo(balance))

    def perform(self, operation, *args):
        ok, message = operation(*args)
        if ok:
            message = f"{message} {banco.mensagem_pos_operacao()}"
            self.refresh_balance()
        self.show_result(ok, message)

    def deposit(self):
        dialog = ValueDialog("Depósito simulado", [("value", "Valor (ex.: 100,00)")], self)
        if dialog.exec() == QDialog.Accepted:
            self.perform(banco.depositar, self.usuario["id"], dialog.values()["value"])

    def withdraw(self):
        dialog = ValueDialog("Saque simulado", [("value", "Valor (ex.: 25,00)")], self)
        if dialog.exec() == QDialog.Accepted:
            self.perform(banco.sacar, self.usuario["id"], dialog.values()["value"])

    def pix(self):
        dialog = ValueDialog("PIX simulado", [
            ("recipient", "Usuário destinatário"),
            ("value", "Valor (ex.: 25,50)")
        ], self)
        if dialog.exec() == QDialog.Accepted:
            values = dialog.values()
            self.perform(
                banco.transferir_pix_simulado,
                self.usuario["id"], values["recipient"], values["value"]
            )

    def logout(self):
        self.usuario = None
        self.login_password.clear()
        self.stack.setCurrentWidget(self.login_page)


def main():
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = BankWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
