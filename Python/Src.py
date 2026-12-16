<<<<<<< HEAD
=======

>>>>>>> 5b326a7 (bb)
import json
import hashlib
import secrets
import hmac
<<<<<<< HEAD
=======
import os
import requests
>>>>>>> 5b326a7 (bb)

from pathlib import Path
from uuid import uuid4
from decimal import Decimal, InvalidOperation
<<<<<<< HEAD
=======
from dotenv import load_dotenv
>>>>>>> 5b326a7 (bb)


# =====================================
# CONFIGURACAO
# =====================================

<<<<<<< HEAD
PASTA_DADOS = Path(__file__).resolve().parent.parent / "Dados"
=======
PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = PASTA_PROJETO / "Dados"
>>>>>>> 5b326a7 (bb)

ARQUIVO_USUARIOS = "Users.json"
ARQUIVO_CONTAS = "contas.json"

<<<<<<< HEAD
PASTA_DADOS.mkdir(parents=True, exist_ok=True)

=======
REPOSITORIO = "radadovale-star/bankDEV_Servidor"
BRANCH = "main"

PASTA_DADOS.mkdir(parents=True, exist_ok=True)

load_dotenv(PASTA_PROJETO / ".env")

TOKEN = os.getenv("BANKDEV_GITHUB_TOKEN")

API_GITHUB = f"https://api.github.com/repos/{REPOSITORIO}/contents"

>>>>>>> 5b326a7 (bb)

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
<<<<<<< HEAD
        raise ValueError(
            f"Erro ao carregar {nome_arquivo}: {erro}"
        )
=======
        raise ValueError(f"Erro em {nome_arquivo}: {erro}")
>>>>>>> 5b326a7 (bb)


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
<<<<<<< HEAD

    nome = nome.strip()

    if not nome:
        return False, "O nome nao pode ficar vazio."

    if len(senha) < 8:
        return False, "A senha precisa ter pelo menos 8 caracteres."

    for usuario in usuarios:
        if usuario["nome"].casefold() == nome.casefold():
            return False, "Esse nome ja esta cadastrado."
=======
    nome = nome.strip()

    if not nome:
        return False, "Nome vazio."

    if len(senha) < 8:
        return False, "A senha precisa ter 8 caracteres."

    for usuario in usuarios:
        if usuario["nome"].casefold() == nome.casefold():
            return False, "Usuario ja cadastrado."
>>>>>>> 5b326a7 (bb)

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

<<<<<<< HEAD
    return True, "Usuario cadastrado com sucesso!"
=======
    return True, "Usuario cadastrado!"
>>>>>>> 5b326a7 (bb)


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
<<<<<<< HEAD
    saldo = Decimal(centavos) / 100
    return f"R$ {saldo:.2f}"
=======
    return f"R$ {Decimal(centavos) / 100:.2f}"
>>>>>>> 5b326a7 (bb)


def depositar(usuario_id, valor):
    centavos = converter_centavos(valor)

    if centavos is None:
        return False, "Valor invalido."

    contas = carregar_contas()

    for conta in contas:
        if conta["usuario_id"] == usuario_id:
            conta["saldo_centavos"] += centavos
            salvar_contas(contas)
<<<<<<< HEAD

=======
>>>>>>> 5b326a7 (bb)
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
<<<<<<< HEAD
=======
# GITHUB
# =====================================

def sincronizar_arquivo(nome_arquivo):
    if not TOKEN:
        return False, "Token do GitHub nao configurado."

    caminho = PASTA_DADOS / nome_arquivo

    if not caminho.exists():
        return False, f"Arquivo {nome_arquivo} nao encontrado."

    with open(caminho, "r", encoding="utf-8") as arquivo:
        conteudo = arquivo.read()

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    url = f"{API_GITHUB}/{nome_arquivo}"

    try:
        resposta = requests.get(
            url,
            headers=headers,
            params={"ref": BRANCH},
            timeout=20
        )

        if resposta.status_code == 200:
            sha = resposta.json()["sha"]

        elif resposta.status_code == 404:
            sha = None

        else:
            resposta.raise_for_status()

        dados = {
            "message": f"Atualizando {nome_arquivo} pelo bankDEV",
            "content": conteudo,
            "branch": BRANCH
        }

        if sha:
            dados["sha"] = sha

        resposta = requests.put(
            url,
            headers=headers,
            json=dados,
            timeout=20
        )

        resposta.raise_for_status()

        return True, f"{nome_arquivo} enviado ao GitHub!"

    except requests.RequestException as erro:
        return False, f"Erro no GitHub: {erro}"


def sincronizar_github():
    resultados = []

    for nome in [ARQUIVO_USUARIOS, ARQUIVO_CONTAS]:
        sucesso, mensagem = sincronizar_arquivo(nome)
        resultados.append((sucesso, mensagem))

        if not sucesso:
            break

    return resultados


# =====================================
>>>>>>> 5b326a7 (bb)
# TESTE
# =====================================

if __name__ == "__main__":

    print("=== bankDEV ===")

    usuarios = carregar_usuarios()
    contas = carregar_contas()

<<<<<<< HEAD
    print("Usuarios cadastrados:", len(usuarios))
    print("Contas existentes:", len(contas))
=======
    print("Usuarios:", len(usuarios))
    print("Contas:", len(contas))

    print("\nSincronizando com GitHub...")

    for sucesso, mensagem in sincronizar_github():
        print(mensagem)
>>>>>>> 5b326a7 (bb)
