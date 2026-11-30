# Zeladoria Urbana — API RESTful

Projeto acadêmico da disciplina Desenvolvimento Backend (UNIT), inspirado no briefing de UI/UX de Vitória de Santo Antão. Plataforma de registro e acompanhamento de ocorrências urbanas, sem vínculo oficial com a prefeitura.

## Funcionalidades

- Cadastro e autenticação JWT de cidadãos e gestores.
- CRUD de usuários, categorias, secretarias e ocorrências, com controle de acesso.
- Protocolo individual, atualização de status, prioridades e histórico.
- Uma foto JPEG, PNG ou WebP por ocorrência (até 5 MB), para usuários autenticados.
- Mapa Leaflet/OpenStreetMap, geolocalização e compartilhamento público voluntário de pontos aproximados.
- Dashboard com indicadores do banco, filtros de período e status, exportação CSV pelo frontend.
- Interfaces App, Site e Gestor integradas à mesma API; tema claro/escuro/automático no App e Site, recursos de acessibilidade e alertas internos de status.
- Acessibilidade em Libras pelo widget oficial VLibras, disponível nas interfaces App, Site e Gestor. Depende de acesso à internet e do serviço externo; evite selecionar dados pessoais para tradução.
- Swagger e testes automatizados.

## Executar no Windows (PowerShell)

Use a branch `backend-flask` ou uma branch derivada dela. Na raiz do repositório:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe migrar_mapa.py
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
.\\.venv\\Scripts\\python.exe -m pip check
.\\.venv\\Scripts\\python.exe criar_gestor.py
.\\.venv\\Scripts\\python.exe app.py
```

O script `migrar_mapa.py` acrescenta a coluna de compartilhamento em bancos anteriores e chama `init_db.py` para criar tabelas faltantes e inicializar bancos novos. Antes de atualizar um banco existente, pare o servidor e faça backup do arquivo `zeladoria.db` e da pasta `uploads/`, se existir. A migração pode ser executada mais de uma vez. O gestor precisa ser criado apenas uma vez por banco; utilize credenciais fictícias para a demonstração.

Python 3.14.2 foi usado no laboratório. O ambiente virtual não precisa ser ativado para os comandos acima.

- Plataforma: http://127.0.0.1:5000/
- Swagger: http://127.0.0.1:5000/docs
- Especificação: http://127.0.0.1:5000/swagger.json
- Health: http://127.0.0.1:5000/api/health

Ctrl+C encerra o servidor. Reiniciar não apaga registros.

## Arquitetura MVC

- **Model:** `models/` — seis entidades SQLAlchemy: Usuario, Secretaria, Categoria, Ocorrencia, Historico e Anexo.
- **Controller:** `controllers/` — endpoints Flask-RESTX, validação, autenticação, permissões e regras de negócio.
- **View:** `views/` — serialização JSON e `templates/index.html` — interface integrada; `static/` — JavaScript e CSS.
- `database/connection.py`: sessões SQLAlchemy, arquivo SQLite e chaves estrangeiras ativadas.
- `app.py`: entrada da aplicação e configuração Swagger/JWT.
- `tests/`: testes da API e do banco.
- `index.html` na raiz: protótipo original de Design, não é a interface servida pelo Flask.

### Relacionamentos

Uma secretaria pode ter várias categorias e ocorrências. Uma categoria pode ter várias ocorrências. Um usuário pode registrar várias ocorrências; visitantes não possuem vínculo de usuário. Uma ocorrência possui vários registros de histórico e no máximo um anexo. As chaves estrangeiras preservam a integridade referencial.

## API e autorização

No Swagger, execute `POST /api/login`, copie o `access_token` e informe `Bearer <token>` em Authorize. O cadastro público cria apenas cidadãos. A chave JWT é lida da variável `JWT_SECRET_KEY` ou de um arquivo local `.jwt_secret` gerado automaticamente. Tokens expiram e ficam em memória no frontend.

| Método | Rota | Acesso / finalidade |
|---|---|---|
| POST | `/api/usuarios` | Cadastro público |
| POST | `/api/login` | Autenticação |
| GET | `/api/usuarios/me` | Perfil autenticado |
| GET | `/api/usuarios` | Gestor |
| GET, PUT, DELETE | `/api/usuarios/{id}` | Próprio usuário ou gestor; exclusão somente pelo gestor |
| GET, POST | `/api/categorias` e `/api/secretarias` | Leitura pública; escrita pelo gestor |
| GET, PUT, DELETE | `/api/categorias/{id}` e `/api/secretarias/{id}` | Leitura pública; escrita pelo gestor |
| GET, POST | `/api/ocorrencias` | Lista autorizada; registro público ou autenticado |
| GET, PUT, DELETE | `/api/ocorrencias/{id}` | Autor ou equipe autorizada, conforme regras da operação |
| PATCH | `/api/ocorrencias/{id}/status` | Gestor ou servidor |
| GET | `/api/ocorrencias/{id}/historico` | Autor ou equipe autorizada |
| GET | `/api/ocorrencias/protocolo/{protocolo}` | Consulta pública limitada a protocolo, status, categoria e data |
| GET, POST | `/api/ocorrencias/{id}/foto` | Autor autenticado ou equipe autorizada |
| GET | `/api/ocorrencias/mapa-publico` | Pontos compartilhados aproximados, sem identificar autores |
| PATCH | `/api/ocorrencias/{id}/mapa-publico` | Compartilhar ou retirar compartilhamento; somente autor |
| GET | `/api/mapa/buscar-endereco?q=...` | Busca externa opcional, mediante configuração |
| GET | `/api/dashboard` | Gestor ou servidor; filtros `dias` e `status` |
| GET | `/api/health` | Verificação de conexão com o banco |

Status: Aberta, Em análise, Em atendimento, Resolvida. Prioridades: Baixa, Média, Alta, Urgente. Respostas HTTP incluem 200, 201, 204, 400, 401, 403, 404, 409, 429 e 503 conforme a operação.

## Configurações e limites

- A cartografia Leaflet/OpenStreetMap depende de internet. A busca externa de endereços requer `GEOAPIFY_API_KEY` no ambiente do servidor; sem ela, a rota retorna 503 com orientação. Nunca publique a chave.
- Os registros não são compartilhados no mapa público por padrão. Pontos compartilhados são aproximados; a consulta por protocolo não expõe endereço, descrição, foto ou dados pessoais.
- Os alertas internos utilizam os dados de status da API e preferências locais do navegador; não são notificações push com o navegador fechado.
- Envio por Gmail, SEI e Gov.br não estão integrados. Não apresente esses serviços como implementados.
- O projeto é acadêmico, não uma aplicação municipal pronta para produção.

## Atualização no PythonAnywhere

O ambiente hospedado tem banco e fotos separados do laboratório. Antes de atualizar, preserve o banco e a pasta de uploads existentes. Em uma sessão Bash no ambiente virtual já configurado:

```bash
cd ~/zeladoria-urbana
git pull --ff-only origin backend-flask
python -m pip install -r requirements.txt
python migrar_mapa.py
python -m unittest discover -s tests -v
python -m pip check
```

Confirme que o ambiente virtual correto está ativo, que a migração foi concluída e que os testes passam. Na aba Web, recarregue o aplicativo. Verifique `/`, `/docs` e `/api/health`. O servidor de desenvolvimento `app.py` não deve ser usado como servidor WSGI hospedado.

## Testes e trabalho em equipe

A versão integrada anterior à revisão final passou 13 testes no laboratório, incluindo autenticação, CRUD, coordenadas, privacidade, dashboard, foto e integridade do banco. A revisão acrescenta uma verificação de migração idempotente com persistência em arquivo; execute novamente a suíte para confirmar a versão entregue.

`main` preserva o protótipo de Design e `backend-flask` recebe a aplicação integrada. Não publique `.venv`, `.db`, `.env`, `.jwt_secret`, uploads, senhas, tokens nem dados pessoais. Cada ambiente possui seu próprio banco.
