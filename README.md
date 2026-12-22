# bankDEV

**Banco virtual fictício desenvolvido por Rada.**

Aplicativo desktop escrito em Python 3 com interface PySide6.

## Tecnologias

- Python 3.12
- PySide6 (interface gráfica)
- JSON (armazenamento local)
- GitHub API (sincronização opcional com o repositório privado)

## Funcionalidades

- Cadastro e login de usuários.
- Senhas armazenadas com PBKDF2-HMAC-SHA256 e salt individual.
- Criação automática de contas.
- Consulta de saldo.
- Depósitos e saques fictícios.
- Transferências entre usuários (PIX simulado).
- Sincronização opcional com `radadovale-star/bankDEV_Servidor`.

## Executável Windows

A cada atualização na branch `main`, o GitHub Actions compila os executáveis:

1. Abra **Actions → Build bankDEV for Windows**.
2. Entre na execução mais recente concluída com sucesso.
3. Baixe o artefato **bankDEV-Windows**.
4. Extraia `bankDEV.exe` e execute. O Python não precisa estar instalado.

O artefato também inclui `SenhaGIT.exe`, utilitário para configurar o token local.

## Desenvolvimento

Requer Python 3.12 ou superior.

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r Config/requirements.txt
python main.py
```

## Sincronização

Configure o token em `Dados/.env`:

```env
BANKDEV_GITHUB_TOKEN=COLE_SEU_TOKEN_AQUI
```

O token precisa de permissão **Contents: Read and write** no repositório privado. Na versão instalada, os dados e o arquivo `.env` ficam em `%APPDATA%/bankDEV/Dados`. Nunca coloque tokens reais no código ou no GitHub.

Sem token, o aplicativo funciona em modo local.

## Aviso

Este projeto é uma simulação educacional. O recurso chamado PIX não acessa o sistema financeiro nem realiza pagamentos reais. Use somente dados fictícios. O GitHub é usado como sincronização experimental de arquivos JSON, não como banco de dados transacional; operações simultâneas podem gerar conflitos.

## Licença

GNU General Public License v3.0 (GPL-3.0).
