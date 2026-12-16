# bankDEV

**Banco virtual ficticio desenvolvido por Rada.**

O bankDEV e um projeto educacional para praticar Java Swing, Python, JSON e integracao com GitHub.

## Tecnologias

- Java Swing: interface grafica.
- Python: regras e operacoes da conta.
- JSON: armazenamento local de usuarios e contas.
- GitHub API: sincronizacao com o repositorio privado de dados.

## Funcionalidades

- Cadastro e login de usuarios.
- Senhas armazenadas com hash PBKDF2.
- Criacao automatica de conta.
- Consulta de saldo.
- Depositos e saques ficticios.
- Transferencias entre usuarios (PIX simulado).
- Sincronizacao dos arquivos JSON com o repositorio servidor.

## Como executar

Instale Python 3 e Java (JDK). Na pasta principal do projeto, instale as dependencias:

```powershell
pip install -r requirements.txt
```

Configure a variavel de ambiente `BANKDEV_GITHUB_TOKEN` com um token de acesso restrito ao repositorio privado `bankDEV_Servidor`, com permissao Contents: Read and write. O token nao deve ser enviado ao GitHub nem distribuido com o aplicativo.

Compile e execute a partir da pasta principal:

```powershell
javac Java/Main.java
java -cp Java Main
```

O Java inicia o Python automaticamente por meio de `Python/Src.py`. O executavel `python` precisa estar disponivel no PATH do Windows (ou `python3` no Linux).

## Estrutura

```text
bankDEV/
|-- Dados/
|   |-- Users.json
|   |-- contas.json
|-- Java/
|   |-- Main.java
|-- Python/
|   |-- Src.py
|-- requirements.txt
|-- README.md
```

## Observacao

Este projeto e apenas uma simulacao escolar. O recurso chamado PIX nao acessa o sistema financeiro nem realiza pagamentos reais. O GitHub e usado apenas como sincronizacao experimental de arquivos; nao e um banco de dados apropriado para dados financeiros reais ou uso simultaneo por varios clientes.

## Licenca

GNU General Public License v3.0 (GPL-3.0).
