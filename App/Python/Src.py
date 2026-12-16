import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4

import requests
from dotenv import load_dotenv


# =========================================================
# CONFIGURACAO
# =========================================================

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_DADOS = Path(os.environ.get("BANKDEV_DATA_DIR", PASTA_PROJETO / "Dados")).expanduser().resolve()

ARQUIVO_USUARIOS = "Users.json"
ARQUIVO_CONTAS = "contas.json"

REPOSITORIO = "radadovale-star/bankDEV_Servidor"
BRANCH = "main"
API_GITHUB = f"https://api.github.com/repos/{REPOSITORIO}/contents"

PASTA_DADOS.mkdir(parents=True, exist_ok=True)

# O token fica localmente em Dados/.env (ou, opcionalmente, na raiz).
# Nenhum token real deve ser versionado no Git.
load_dotenv(PASTA_DADOS / ".env")
load_dotenv(PASTA_PROJETO / ".env", override=False)
TOKEN = os.getenv("BANKDEV_GITHUB_TOKEN")


# =========================================================
# JSON LOCAL
# =========================================================

def carregar_json(nome_arquivo):
    caminho = PASTA_DADOS / nome_arquivo

    if not caminho.exists() or caminho.stat().st_size == 0:
        return []

    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except json.JSONDecodeError as erro:
        raise ValueError(f"{nome_arquivo} esta com JSON invalido: {erro}")

    if not isinstance(dados, list):
        raise ValueError(f"{nome_arquivo} precisa conter uma lista.")

    return dados


def salvar_json(nome_arquivo, dados):
    caminho = PASTA_DADOS / nome_arquivo
    temporario = caminho.with_suffix(caminho.suffix + ".tmp")

    with temporario.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    temporario.replace(caminho)


def carregar_usuarios():
    return carregar_json(ARQUIVO_USUARIOS)


def salvar_usuarios(usuarios):
    salvar_json(ARQUIVO_USUARIOS, usuarios)


def carregar_contas():
    return carregar_json(ARQUIVO_CONTAS)


def salvar_contas(contas):
    salvar_json(ARQUIVO_CONTAS, contas)


# =========================================================
# SENHAS
# =========================================================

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
    _, calculado = gerar_hash(senha, salt)
    return hmac.compare_digest(calculado, hash_salvo)


# =========================================================
# USUARIOS E CONTAS
# =========================================================

def criar_conta(usuario_id):
    contas = carregar_contas()

    conta = {
        "id": str(uuid4()),
        "usuario_id": usuario_id,
        "saldo_centavos": 0
    }

    contas.append(conta)
    salvar_contas(contas)
    return conta


def consultar_conta(usuario_id):
    for conta in carregar_contas():
        if conta.get("usuario_id") == usuario_id:
            return conta
    return None


def cadastrar_usuario(nome, senha):
    nome = str(nome).strip()
    senha = str(senha)

    if not nome:
        return False, "Digite um nome de usuario.", None

    if len(nome) > 40:
        return False, "O nome pode ter no maximo 40 caracteres.", None

    if len(senha) < 8:
        return False, "A senha precisa ter pelo menos 8 caracteres.", None

    usuarios = carregar_usuarios()

    for usuario in usuarios:
        if usuario.get("nome", "").casefold() == nome.casefold():
            return False, "Esse usuario ja existe.", None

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

    return True, "Conta criada com sucesso!", novo_usuario


def autenticar_usuario(nome, senha):
    nome = str(nome).strip()

    for usuario in carregar_usuarios():
        if usuario.get("nome", "").casefold() == nome.casefold():
            if verificar_senha(
                str(senha),
                usuario["senha_salt"],
                usuario["senha_hash"]
            ):
                return usuario
            return None

    return None


# =========================================================
# SALDO E OPERACOES SIMULADAS
# =========================================================

def converter_centavos(valor):
    try:
        numero = Decimal(str(valor).replace(",", "."))
        if not numero.is_finite() or numero <= 0:
            return None
        if numero != numero.quantize(Decimal("0.01")):
            return None
        return int(numero * 100)
    except (InvalidOperation, ValueError):
        return None


def formatar_saldo(centavos):
    return f"R$ {Decimal(centavos) / 100:.2f}".replace(".", ",")


def consultar_saldo(usuario_id):
    conta = consultar_conta(usuario_id)
    return None if conta is None else conta["saldo_centavos"]


def depositar(usuario_id, valor):
    centavos = converter_centavos(valor)
    if centavos is None:
        return False, "Informe um valor positivo com no maximo duas casas decimais."

    contas = carregar_contas()
    for conta in contas:
        if conta.get("usuario_id") == usuario_id:
            conta["saldo_centavos"] += centavos
            salvar_contas(contas)
            return True, "Deposito de simulacao realizado."

    return False, "Conta nao encontrada."


def sacar(usuario_id, valor):
    centavos = converter_centavos(valor)
    if centavos is None:
        return False, "Informe um valor positivo com no maximo duas casas decimais."

    contas = carregar_contas()
    for conta in contas:
        if conta.get("usuario_id") == usuario_id:
            if conta["saldo_centavos"] < centavos:
                return False, "Saldo insuficiente."
            conta["saldo_centavos"] -= centavos
            salvar_contas(contas)
            return True, "Saque de simulacao realizado."

    return False, "Conta nao encontrada."


def transferir_pix_simulado(usuario_id, destinatario_nome, valor):
    centavos = converter_centavos(valor)
    if centavos is None:
        return False, "Informe um valor positivo com no maximo duas casas decimais."

    destinatario_nome = str(destinatario_nome).strip()
    if not destinatario_nome:
        return False, "Informe o usuario que vai receber."

    usuarios = carregar_usuarios()
    destinatario = next(
        (u for u in usuarios
         if u.get("nome", "").casefold() == destinatario_nome.casefold()),
        None
    )

    if destinatario is None:
        return False, "Usuario destinatario nao encontrado."

    if destinatario["id"] == usuario_id:
        return False, "Voce nao pode transferir para sua propria conta."

    contas = carregar_contas()
    origem = next(
        (c for c in contas if c.get("usuario_id") == usuario_id),
        None
    )
    destino = next(
        (c for c in contas if c.get("usuario_id") == destinatario["id"]),
        None
    )

    if origem is None or destino is None:
        return False, "Conta de origem ou destino nao encontrada."

    if origem["saldo_centavos"] < centavos:
        return False, "Saldo insuficiente."

    # Atualiza as duas contas e grava o arquivo uma unica vez.
    origem["saldo_centavos"] -= centavos
    destino["saldo_centavos"] += centavos
    salvar_contas(contas)

    return True, f"Transferencia simulada enviada para {destinatario['nome']}."


# =========================================================
# SINCRONIZACAO COM O REPOSITORIO PRIVADO
# =========================================================

# Guarda o SHA recebido do GitHub para evitar sobrescrever
# uma versao remota que mudou depois do download.
SHAS_REMOTOS = {}
DADOS_LOCAIS_PENDENTES = set()


def headers_github():
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


def diagnosticar_acesso_github():
    """Confirma se o token consegue acessar o repositorio privado."""
    if not TOKEN:
        return False, "Token BANKDEV_GITHUB_TOKEN nao encontrado. Configure-o no .env."

    try:
        resposta = requests.get(
            f"https://api.github.com/repos/{REPOSITORIO}",
            headers=headers_github(),
            timeout=15
        )

        if resposta.status_code == 401:
            return False, "Token invalido ou expirado (HTTP 401)."
        if resposta.status_code == 403:
            return False, "GitHub recusou o acesso (HTTP 403). Verifique permissoes e limites da API."
        if resposta.status_code == 404:
            return False, "Repositorio privado nao encontrado para este token (HTTP 404). Confira o nome do repositorio e a permissao Contents."
        resposta.raise_for_status()
        return True, "Token aceito e repositorio acessivel."

    except requests.RequestException as erro:
        return False, f"Nao foi possivel validar o token: {erro}"


def atualizar_arquivo_remoto(nome_arquivo):
    """Baixa o JSON remoto sem apagar dados locais ainda nao enviados."""
    if not TOKEN:
        return True, "Modo local: token nao configurado."

    url = f"{API_GITHUB}/{nome_arquivo}"

    try:
        resposta = requests.get(
            url,
            headers=headers_github(),
            params={"ref": BRANCH},
            timeout=20
        )

        if resposta.status_code == 404:
            return False, (
                f"GitHub retornou 404 ao ler {nome_arquivo}. O arquivo existe no servidor; "
                "verifique se o token tem Contents: Read and write no repositorio privado."
            )
        else:
            resposta.raise_for_status()
            remoto = resposta.json()

            if remoto.get("encoding") != "base64":
                return False, f"Formato inesperado em {nome_arquivo}."

            conteudo = base64.b64decode(remoto["content"]).decode("utf-8")
            dados_remotos = json.loads(conteudo)
            if not isinstance(dados_remotos, list):
                return False, f"{nome_arquivo} remoto nao contem uma lista JSON."
            SHAS_REMOTOS[nome_arquivo] = remoto["sha"]

        caminho_local = PASTA_DADOS / nome_arquivo
        dados_locais = carregar_json(nome_arquivo) if caminho_local.exists() else []

        # Se o servidor esta vazio, preserva os dados locais para recupera-los.
        if not dados_remotos and dados_locais:
            DADOS_LOCAIS_PENDENTES.add(nome_arquivo)
            return True, f"{nome_arquivo}: dados locais preservados para sincronizacao."

        salvar_json(nome_arquivo, dados_remotos)
        return True, f"{nome_arquivo} baixado do servidor."

    except (requests.RequestException, ValueError, KeyError) as erro:
        detalhe = ""
        if isinstance(erro, requests.HTTPError) and erro.response is not None:
            try:
                detalhe = erro.response.json().get("message", "")
            except ValueError:
                detalhe = erro.response.text[:300]
        if detalhe:
            return False, f"Falha ao baixar {nome_arquivo}: {erro}. GitHub: {detalhe}"
        return False, f"Falha ao baixar {nome_arquivo}: {erro}"


def atualizar_dados_remotos():
    """Valida o token, atualiza os JSON e recupera dados locais pendentes."""
    if not TOKEN:
        return True, "Token nao configurado; usando dados locais."

    ok, mensagem = diagnosticar_acesso_github()
    if not ok:
        return False, mensagem

    for nome_arquivo in (ARQUIVO_USUARIOS, ARQUIVO_CONTAS):
        ok, mensagem = atualizar_arquivo_remoto(nome_arquivo)
        if not ok:
            return False, mensagem

    # Se os arquivos remotos estavam vazios, envia os dados locais preservados.
    for nome_arquivo in tuple(DADOS_LOCAIS_PENDENTES):
        ok, mensagem = sincronizar_arquivo(nome_arquivo)
        if not ok:
            return False, f"Dados locais preservados, mas o envio falhou: {mensagem}"
        DADOS_LOCAIS_PENDENTES.discard(nome_arquivo)

    return True, "Dados atualizados do servidor."


def sincronizar_arquivo(nome_arquivo):
    if not TOKEN:
        return True, "Token nao configurado; dados salvos somente localmente."

    caminho = PASTA_DADOS / nome_arquivo
    if not caminho.exists():
        return False, f"Arquivo local nao encontrado: {nome_arquivo}"

    conteudo = caminho.read_text(encoding="utf-8")
    url = f"{API_GITHUB}/{nome_arquivo}"

    payload = {
        "message": f"Atualiza {nome_arquivo} pelo bankDEV",
        "content": base64.b64encode(conteudo.encode("utf-8")).decode("ascii"),
        "branch": BRANCH
    }

    sha = SHAS_REMOTOS.get(nome_arquivo)
    if sha:
        payload["sha"] = sha

    try:
        resposta = requests.put(
            url,
            headers=headers_github(),
            json=payload,
            timeout=20
        )

        if resposta.status_code == 409:
            return False, (
                f"Conflito em {nome_arquivo}: o servidor mudou durante a "
                "operacao. Atualize os dados e tente novamente."
            )

        resposta.raise_for_status()
        resultado = resposta.json()
        SHAS_REMOTOS[nome_arquivo] = resultado.get("content", {}).get("sha")

        return True, f"{nome_arquivo} sincronizado com o GitHub."

    except requests.RequestException as erro:
        detalhe = ""
        if isinstance(erro, requests.HTTPError) and erro.response is not None:
            try:
                detalhe = erro.response.json().get("message", "")
            except ValueError:
                detalhe = erro.response.text[:300]
        if detalhe:
            return False, f"Falha ao enviar {nome_arquivo}: {erro}. GitHub: {detalhe}"
        return False, f"Falha ao enviar {nome_arquivo}: {erro}"


def sincronizar_github():
    mensagens = []

    for nome_arquivo in (ARQUIVO_USUARIOS, ARQUIVO_CONTAS):
        ok, mensagem = sincronizar_arquivo(nome_arquivo)
        mensagens.append(mensagem)

        if not ok:
            break

    return mensagens


def mensagem_pos_operacao():
    if not TOKEN:
        return "AVISO: token ausente; alteracoes salvas somente neste computador."

    mensagens = []
    for nome_arquivo in (ARQUIVO_USUARIOS, ARQUIVO_CONTAS):
        ok, mensagem = sincronizar_arquivo(nome_arquivo)
        mensagens.append(mensagem)
        if not ok:
            mensagens.append(
                "Os dados continuam salvos localmente. Corrija o acesso ao GitHub e tente novamente."
            )
            break
    return " ".join(mensagens)


# =========================================================
# PROTOCOLO JAVA <-> PYTHON
# O Java envia uma linha JSON pela entrada padrao.
# O Python responde em 5 linhas: status e campos em Base64.
# =========================================================

def codificar(texto):
    return base64.b64encode(str(texto).encode("utf-8")).decode("ascii")


def responder(ok, mensagem, usuario=None, saldo=None):
    usuario = usuario or {}
    linhas = [
        "OK" if ok else "ERRO",
        codificar(mensagem),
        codificar(usuario.get("id", "")),
        codificar(usuario.get("nome", "")),
        "" if saldo is None else str(int(saldo))
    ]
    sys.stdout.write("\n".join(linhas) + "\n")
    sys.stdout.flush()


def executar_requisicao(req):
    acao = req.get("acao")

    if acao == "cadastrar":
        ok, mensagem, usuario = cadastrar_usuario(
            req.get("nome", ""), req.get("senha", "")
        )
        if not ok:
            responder(False, mensagem)
            return

        complemento = mensagem_pos_operacao()
        responder(True, f"{mensagem} {complemento}", usuario, 0)
        return

    if acao == "login":
        usuario = autenticar_usuario(
            req.get("nome", ""), req.get("senha", "")
        )
        if usuario is None:
            responder(False, "Usuario ou senha incorretos.")
            return

        saldo = consultar_saldo(usuario["id"])
        if saldo is None:
            responder(False, "A conta deste usuario nao foi encontrada.")
            return

        responder(True, "Login realizado.", usuario, saldo)
        return

    usuario_id = str(req.get("usuario_id", ""))

    if acao == "saldo":
        saldo = consultar_saldo(usuario_id)
        if saldo is None:
            responder(False, "Conta nao encontrada.")
        else:
            responder(True, "Saldo atualizado.", saldo=saldo)
        return

    if acao == "depositar":
        ok, mensagem = depositar(usuario_id, req.get("valor", ""))
        if ok:
            mensagem += " " + mensagem_pos_operacao()
        responder(ok, mensagem, saldo=consultar_saldo(usuario_id))
        return

    if acao == "sacar":
        ok, mensagem = sacar(usuario_id, req.get("valor", ""))
        if ok:
            mensagem += " " + mensagem_pos_operacao()
        responder(ok, mensagem, saldo=consultar_saldo(usuario_id))
        return

    if acao == "pix":
        ok, mensagem = transferir_pix_simulado(
            usuario_id,
            req.get("destinatario", ""),
            req.get("valor", "")
        )
        if ok:
            mensagem += " " + mensagem_pos_operacao()
        responder(ok, mensagem, saldo=consultar_saldo(usuario_id))
        return

    responder(False, "Acao desconhecida.")


def main():
    try:
        linha = sys.stdin.readline()
        if not linha:
            responder(False, "Nenhuma requisicao recebida.")
            return
        req = json.loads(linha)
        if not isinstance(req, dict):
            raise ValueError("A requisicao precisa ser um objeto JSON.")
        ok, mensagem = atualizar_dados_remotos()
        if not ok:
            responder(False, mensagem)
            return

        executar_requisicao(req)
    except Exception as erro:
        responder(False, f"Erro interno: {erro}")


if __name__ == "__main__":
    main()
