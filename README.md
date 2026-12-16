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
- Sincronizacao dos arquivos JSON com o repositorio privado.

## Como abrir

No Windows, de dois cliques em **main.pyw** para abrir o bankDEV sem deixar uma janela de terminal aberta.

O inicializador:
1. Cria um ambiente Python isolado em `.venv`.
2. Instala automaticamente as bibliotecas de `requirements.txt`, se estiverem faltando.
3. Compila o Java quando necessario.
4. Abre a interface grafica.

Tambem e possivel iniciar com `python main.py`. Na primeira execucao, e necessario ter **Python 3** e **Java JDK** instalados. O Python e necessario para executar o inicializador; o JDK inclui o compilador `javac`.

## Sincronizacao com o servidor

O repositorio remoto e `radadovale-star/bankDEV_Servidor`. Para sincronizar, configure o token localmente em um arquivo `.env` na pasta principal do projeto:

```env
BANKDEV_GITHUB_TOKEN=COLE_SEU_TOKEN_AQUI
```

O token precisa ter permissao **Contents: Read and write** no repositorio privado. Nunca coloque o token diretamente no codigo, em arquivos enviados ao GitHub ou em uma distribuicao publica do aplicativo.

Se o token estiver ausente, o programa informa que esta trabalhando apenas com os dados locais. Se o GitHub recusar o acesso, a mensagem agora diferencia token invalido, falta de permissao e repositorio inacessivel.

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
|-- main.py
|-- main.pyw
|-- requirements.txt
```

## Aviso

Este projeto e apenas uma simulacao escolar. O recurso chamado PIX nao acessa o sistema financeiro nem realiza pagamentos reais. Use somente dados ficticios. O GitHub e usado como sincronizacao experimental de arquivos, nao como banco de dados transacional; operacoes simultaneas em varios computadores ainda podem gerar conflitos.

## Licenca

GNU General Public License v3.0 (GPL-3.0).
