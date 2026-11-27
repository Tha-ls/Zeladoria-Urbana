# Zeladoria Urbana — atualização 0.2

Extraia sobre a pasta existente, mantendo `.venv`, `zeladoria.db`, `requirements.txt`, modelos, conexão, testes anteriores e templates. Esta atualização não contém banco nem credenciais. Pare o Flask antes de extrair.

## Executar

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe criar_gestor.py
.\.venv\Scripts\python.exe app.py
```

Swagger: http://127.0.0.1:5000/docs. Para autenticar, POST /api/login e copie o `access_token`; no botão Authorize, informe `Bearer ` seguido do token. O token expira (configuração padrão do Flask-JWT-Extended); entre novamente quando necessário.

## Rotas

- `POST /api/usuarios` (cadastro público, perfil cidadão); `GET /api/usuarios` (gestor); `GET /api/usuarios/me`; `GET`, `PUT`, `DELETE /api/usuarios/{id}` (exclusão pelo gestor, quando sem vínculos).
- `POST /api/login` (JWT).
- `GET`, `POST /api/categorias` e `/api/secretarias`; `GET`, `PUT`, `DELETE` em cada item (escrita pelo gestor).
- `GET`, `POST /api/ocorrencias`; `GET`, `PUT`, `DELETE /api/ocorrencias/{id}`; `PATCH /api/ocorrencias/{id}/status` (gestor ou servidor); `GET /api/ocorrencias/{id}/historico`.
- `GET /api/ocorrencias/protocolo/{protocolo}`: público, apenas status, categoria e data, sem endereço, descrição ou dados pessoais. Visitantes podem registrar uma ocorrência e usar seu protocolo para acompanhá-la.
- `GET /api/dashboard` (gestor ou servidor); `GET /api/health`.

O histórico é gerado automaticamente, não editável pela API. A exclusão de uma ocorrência exclui seu histórico por cascata conforme o modelo original. A edição de ocorrências por cidadãos só é permitida enquanto abertas. Criação de gestor exige acesso local ao script. Não use credenciais reais ou dados pessoais nos testes de laboratório. O banco e a chave JWT local (.jwt_secret) devem ficar fora do Git. O servidor é local e para desenvolvimento.

## Pendências

- Executar os seis testes no laboratório (três anteriores + três novos). A atualização teve verificação de sintaxe e os três testes do banco original passaram no ambiente de preparação; não foi possível executar os testes Flask nesse ambiente.
- Conectar o HTML existente por fetch e substituir os mocks. Login administrativo e controle de visibilidade no frontend; dados de conta não devem permanecer em localStorage.
- Atualizar README, revisar o Swagger e testar a interface integrada; fotos, GPS real, SEI real e Gov.br não foram implementados. Slides e apresentação em inglês.
