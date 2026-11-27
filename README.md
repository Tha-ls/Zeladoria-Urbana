# Zeladoria Urbana — API RESTful

Projeto acadêmico de Desenvolvimento Backend (UNIT), inspirado no briefing de UI/UX de Vitória de Santo Antão. Não é um serviço oficial da prefeitura.

## Executar no Windows (PowerShell)

Na raiz do repositório, na branch `backend-flask` ou em uma branch derivada dela:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe init_db.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe criar_gestor.py
.\.venv\Scripts\python.exe app.py
```

Crie o gestor apenas uma vez por banco local, com e-mail e senha fictícios (mínimo 8 caracteres). Não use senhas pessoais. Python 3.14.2 foi usado na validação inicial no laboratório. Não é necessário ativar a venv nem instalar um servidor de banco. A instalação de dependências exige acesso ao PyPI; depois, a aplicação principal funciona localmente.

- Aplicação: http://127.0.0.1:5000/ (redireciona para `/prototipo`)
- Swagger: http://127.0.0.1:5000/docs
- Health: http://127.0.0.1:5000/api/health

Para parar o servidor: Ctrl+C. Reiniciar não apaga registros. `init_db.py` cria as tabelas e popula o catálogo em um banco novo. Não é uma ferramenta de migração de tabelas existentes.

## Arquitetura MVC

- `models/`: Usuario, Secretaria, Categoria, Ocorrencia e Historico (SQLAlchemy).
- `database/connection.py`: conexão SQLite, sessões e verificação de chaves estrangeiras.
- `controllers/`: endpoints, regras de negócio, autenticação e autorização.
- `views/`: serialização JSON e schemas.
- `templates/index.html`: frontend integrado, servido pelo Flask (não abrir diretamente).
- `index.html` na raiz: protótipo original, preservado para o trabalho de design.
- `tests/`: testes unitários do banco e testes HTTP da API com SQLite em memória.

## API e autorização

No Swagger, execute `POST /api/login`, copie o `access_token` e informe `Bearer <token>` em Authorize. O cadastro público sempre cria um cidadão. Gestor é criado pelo script local. Tokens ficam em memória no frontend e expiram; recarregar a página pode exigir login.

| Método | Rota | Acesso / finalidade |
|---|---|---|
| POST | /api/usuarios | Cadastro público |
| POST | /api/login | Autenticação |
| GET | /api/usuarios/me | Perfil autenticado |
| GET | /api/usuarios | Gestor |
| GET, PUT, DELETE | /api/usuarios/{id} | Próprio usuário ou gestor; exclusão pelo gestor |
| GET, POST | /api/categorias e /api/secretarias | Leitura pública; escrita pelo gestor |
| GET, PUT, DELETE | /api/categorias/{id} e /api/secretarias/{id} | Leitura pública; escrita pelo gestor |
| GET, POST | /api/ocorrencias | Lista autorizada; abertura pública ou autenticada |
| GET, PUT, DELETE | /api/ocorrencias/{id} | Dono ou equipe autorizada, conforme regras de edição/exclusão |
| PATCH | /api/ocorrencias/{id}/status | Gestor ou servidor |
| GET | /api/ocorrencias/{id}/historico | Dono ou equipe autorizada |
| GET | /api/ocorrencias/protocolo/{protocolo} | Consulta pública limitada, sem endereço, descrição ou dados pessoais |
| GET | /api/dashboard | Gestor ou servidor |
| GET | /api/health | Verificação da API |

O histórico é gerado automaticamente. Status: Aberta, Em análise, Em atendimento, Resolvida. Prioridades: Baixa, Média, Alta, Urgente. Respostas incluem 200, 201, 204, 400, 401, 403, 404 e 409 conforme a operação.

## Trabalho em equipe

A branch `main` mantém o protótipo de Design no GitHub Pages; o backend é desenvolvido em `backend-flask`. Crie branches de funcionalidade a partir dela e abra pull requests com base `backend-flask`, não `main`. Não publique `.venv`, arquivos `.db`, `.env`, `.jwt_secret`, dados pessoais, tokens ou senhas. O banco e a chave JWT são locais; cada integrante cria seu próprio banco e gestor.

## Estado e escopo

No laboratório, os seis testes da versão 0.2 passaram e o fluxo de cadastro, ocorrência, alteração de status, atualização e persistência após reiniciar foi validado. A atualização de manutenção acrescenta três testes que ainda devem ser executados no laboratório. Mapa e geolocalização reais, upload de fotos e validação dos relatórios são as frentes restantes. SEI e Gov.br não estão integrados; não apresentar dados demonstrativos como oficiais. O servidor Flask de desenvolvimento não é uma hospedagem de produção.
