# Zeladoria Urbana — API RESTful (base inicial)

Projeto acadêmico baseado no protótipo UI/UX de Vitória de Santo Antão. Não é um serviço oficial.

## Executar no Windows
Na raiz do projeto, após criar a `.venv` e instalar as dependências (Flask, Flask-RESTX, SQLAlchemy e Flask-JWT-Extended):

```powershell
.\.venv\Scripts\python.exe init_db.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe app.py
```

- Swagger: http://127.0.0.1:5000/docs
- Health: http://127.0.0.1:5000/api/health
- Categorias: http://127.0.0.1:5000/api/categorias
- Secretarias: http://127.0.0.1:5000/api/secretarias
- Protótipo original: http://127.0.0.1:5000/prototipo

O script `init_db.py` pode ser executado novamente sem apagar dados ou duplicar o catálogo inicial. O banco é `zeladoria.db`, na raiz. Os setores são exemplos acadêmicos. As datas são UTC. A ocorrência permite usuário nulo para futura abertura como visitante; o protocolo é aleatório. Chaves estrangeiras são verificadas pelo SQLite.

## Estrutura MVC
- `models/`: cinco entidades SQLAlchemy.
- `controllers/`: endpoints; nesta etapa, leitura do catálogo.
- `views/`: schemas de resposta e serialização Flask-RESTX.
- `database/`: conexão e sessões SQLite.
- `templates/`: HTML original, ainda demonstrativo, sem ligação à API.

## Próximas etapas
CRUD e validação das entidades, geração de histórico transacional, autenticação JWT e autorização por perfil, integração do HTML (substituir localStorage e login demonstrativo; não usar credenciais reais no protótipo), testes HTTP, documentação, apresentação. Não há integração real com SEI/Gov.br. O mapa, os relatórios e o login do protótipo continuam simulados. Não publicar esta base como serviço real.
