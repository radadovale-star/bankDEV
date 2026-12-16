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

**Versao Windows:** baixe `bankDEV-Setup.exe` nos artefatos da ultima execucao bem-sucedida do workflow **Build bankDEV for Windows** (GitHub → Actions). O instalador inclui o runtime Java e o worker Python com suas dependencias; nao exige Java ou Python previamente instalados.

**Modo desenvolvimento:** execute `main.py` para iniciar o aplicativo. O inicializador prepara o ambiente Python, instala as dependencias e compila a interface Java quando necessario.

O inicializador:
1. Cria um ambiente Python isolado em `Sistema/ambiente`.
2. Instala automaticamente as bibliotecas de `Config/requirements.txt`, se estiverem faltando.
3. Compila o Java quando necessario.
4. Abre a interface grafica.

Tambem e possivel iniciar com `python main.py`. Na primeira execucao, e necessario ter **Python 3** e **Java JDK** instalados. O Python e necessario para executar o inicializador; o JDK inclui o compilador `javac`.

## Sincronizacao com o servidor

O repositorio remoto e `radadovale-star/bankDEV_Servidor`. Para sincronizar, configure o token localmente em um arquivo `Dados/.env`:

```env
BANKDEV_GITHUB_TOKEN=COLE_SEU_TOKEN_AQUI
```

O token precisa ter permissao **Contents: Read and write** no repositorio privado. Na versao instalada, guarde-o em `%APPDATA%/bankDEV/Dados/.env`. No modo desenvolvimento, use `Dados/.env`. Nunca coloque o token diretamente no codigo, em arquivos enviados ao GitHub ou dentro do instalador.

Se o token estiver ausente, o programa informa que esta trabalhando apenas com os dados locais. Se o GitHub recusar o acesso, a mensagem agora diferencia token invalido, falta de permissao e repositorio inacessivel.

## Estrutura

```text
bankDEV/
|-- main.py                 # ponto de entrada
|-- App/
|   |-- Java/Main.java      # interface grafica
|   |-- Python/Src.py       # logica e sincronizacao
|-- Config/
|   |-- requirements.txt
|   |-- .env.example
|-- Dados/
|   |-- Users.json
|   |-- contas.json
|   |-- .env                # token local, nao versionar
|-- Sistema/
|   |-- ambiente/           # criado automaticamente
|   |-- logs/               # logs do aplicativo
|-- README.md
|-- LICENSE
|-- .gitignore
```

## Aviso

Este projeto e apenas uma simulacao escolar. O recurso chamado PIX nao acessa o sistema financeiro nem realiza pagamentos reais. Use somente dados ficticios. O GitHub e usado como sincronizacao experimental de arquivos, nao como banco de dados transacional; operacoes simultaneas em varios computadores ainda podem gerar conflitos.

## Licenca

GNU General Public License v3.0 (GPL-3.0).
