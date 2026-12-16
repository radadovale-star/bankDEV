# bankDEV

**Banco virtual ficticio desenvolvido por Rada.**

O bankDEV e um projeto educacional para praticar Java Swing, Python, JSON e integracao com GitHub.

## Tecnologias

- Java Swing: interface grafica.
- Python: regras e operacoes das contas.
- JSON: armazenamento dos usuarios e contas de teste.
- GitHub API: sincronizacao experimental com o repositorio privado do servidor.

## Funcionalidades

- Cadastro e login de usuarios.
- Senhas armazenadas com hash PBKDF2 e salt individual.
- Criacao automatica de contas.
- Consulta de saldo.
- Depositos e saques ficticios.
- Transferencias entre usuarios (PIX simulado).
- Atualizacao dos JSON remotos antes de cada requisicao.
- Envio das alteracoes ao repositorio servidor depois das operacoes.

## Como executar

Instale Python 3 e Java (JDK). Na pasta principal do projeto, instale as dependencias:

```powershell
pip install -r requirements.txt
```

Configure a variavel de ambiente `BANKDEV_GITHUB_TOKEN` ou um arquivo `.env` local com acesso restrito ao repositorio privado `bankDEV_Servidor` e permissao Contents: Read and write. Nunca envie o token ao GitHub nem o distribua com o aplicativo.

Compile e execute a partir da pasta principal:

```powershell
javac Java/Main.java
java -cp Java Main
```

O Java inicia automaticamente `Python/Src.py` e troca mensagens com ele por JSON usando a entrada e a saida padrao. O comando `python` precisa estar disponivel no PATH do Windows (ou `python3` no Linux).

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

## Aviso

Este projeto e apenas uma simulacao escolar. O recurso chamado PIX nao acessa o sistema financeiro nem realiza pagamentos reais. Use somente dados ficticios. O GitHub e usado como sincronizacao experimental de arquivos, nao como banco de dados transacional; operacoes simultaneas em varios computadores ainda podem gerar conflitos.

## Licenca

GNU General Public License v3.0 (GPL-3.0).
