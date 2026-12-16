import json
import hashlib
import secrets
import hmac

from pathlib import Path
from uuid import uuid4
from decimal import Decimal, InvalidOperation


# =====================================
# CONFIGURACAO
# =====================================

PASTA_DADOS = Path(__file__).resolve().parent.parent / "Dados"

ARQUIVO_USUARIOS = "Users.json"
ARQUIVO_CONTAS = "contas.json"

PASTA_DADOS.mkdir(parents=True, exist_ok=True)


# =====================================
# SISTEMA JSON
# =====================================

def carregar_json(nome_arquivo):
    caminho = PASTA_DADOS / nome_arquivo

    if not caminho.exists() or caminho.stat().st_size == 0:
        return []

    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        if not isinstance(dados, list):
            raise ValueError("O JSON precisa conter uma lista.")

        return dados

    except (json.JSONDecodeError, ValueError) as erro:
        raise ValueError(
            f"Erro ao carregar {nome_arquivo}: {erro}"
        )


def salvar_json(nome_arquivo, dados):
    caminho = PASTA_DADOS / nome_arquivo
    temporario = caminho.with_suffix(".tmp")

    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    temporario.replace(caminho)


# =====================================
# SENHAS
# =====================================

def gerar_hash(senha, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    resultado = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    )

    return salt, resultado.hex()


def verificar_senha(senha, salt, hash_salvo):
    _, hash_calculado = gerar_hash(senha, salt)

    return hmac.compare_digest(hash_calculado, hash_salvo)


# =====================================
# USUARIOS
# =====================================

def carregar_usuarios():
    return carregar_json(ARQUIVO_USUARIOS)


def salvar_usuarios(usuarios):
    salvar_json(ARQUIVO_USUARIOS, usuarios)


def cadastrar_usuario(nome, senha):
    usuarios = carregar_usuarios()

    nome = nome.strip()

    if not nome:
        return False, "O nome nao pode ficar vazio."

    if len(senha) < 8:
        return False, "A senha precisa ter pelo menos 8 caracteres."

    for usuario in usuarios:
        if usuario["nome"].casefold() == nome.casefold():
            return False, "Esse nome ja esta cadastrado."

    salt, senha_hash = gerar_hash(senha)

    novo_usuario = {
        "id": str(uuid4()),
        "nome": nome,
        "senha_salt": salt,
        "senha_hash": senha_hash
    }

    usuarios.append(novo_usuario)
    salvar_usuarios(usuarios)

    criar_conta(novo_usuario["id"])

    return True, "Usuario cadastrado com sucesso!"


def autenticar_usuario(nome, senha):
    usuarios = carregar_usuarios()

    for usuario in usuarios:
        if usuario["nome"].casefold() == nome.strip().casefold():

            if verificar_senha(
                senha,
                usuario["senha_salt"],
                usuario["senha_hash"]
            ):
                return usuario

            return None

    return None


# =====================================
# CONTAS
# =====================================

def carregar_contas():
    return carregar_json(ARQUIVO_CONTAS)


def salvar_contas(contas):
    salvar_json(ARQUIVO_CONTAS, contas)


def criar_conta(usuario_id):
    contas = carregar_contas()

    nova_conta = {
        "id": str(uuid4()),
        "usuario_id": usuario_id,
        "saldo_centavos": 0
    }

    contas.append(nova_conta)
    salvar_contas(contas)

    return nova_conta


def consultar_conta(usuario_id):
    contas = carregar_contas()

    for conta in contas:
        if conta["usuario_id"] == usuario_id:
            return conta

    return None


# =====================================
# DINHEIRO
# =====================================

def converter_centavos(valor):
    try:
        valor = Decimal(str(valor))

        if not valor.is_finite() or valor <= 0:
            return None

        if valor != valor.quantize(Decimal("0.01")):
            return None

        return int(valor * 100)

    except (InvalidOperation, ValueError):
        return None


def formatar_saldo(centavos):
    saldo = Decimal(centavos) / 100
    return f"R$ {saldo:.2f}"


def depositar(usuario_id, valor):
    centavos = converter_centavos(valor)

    if centavos is None:
        return False, "Valor invalido."

    contas = carregar_contas()

    for conta in contas:
        if conta["usuario_id"] == usuario_id:
            conta["saldo_centavos"] += centavos
            salvar_contas(contas)

            return True, "Deposito realizado!"

    return False, "Conta nao encontrada."


def sacar(usuario_id, valor):
    centavos = converter_centavos(valor)

    if centavos is None:
        return False, "Valor invalido."

    contas = carregar_contas()

    for conta in contas:
        if conta["usuario_id"] == usuario_id:

            if conta["saldo_centavos"] < centavos:
                return False, "Saldo insuficiente."

            conta["saldo_centavos"] -= centavos
            salvar_contas(contas)

            return True, "Saque realizado!"

    return False, "Conta nao encontrada."


# =====================================
# TESTE
# =====================================

if __name__ == "__main__":

    print("=== bankDEV ===")

    usuarios = carregar_usuarios()
    contas = carregar_contas()

    print("Usuarios cadastrados:", len(usuarios))
    print("Contas existentes:", len(contas))
