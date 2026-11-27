# Redesign — Zeladoria Urbana

Camada visual azul institucional, compatível com a versão integrada da etapa 4 + correção de atualização + preparação da equipe. Não modifica os models, controllers, SQLite, JWT ou dependências Python.

## Instalação (PowerShell, na raiz do projeto)

1. Pare o Flask (Ctrl+C).
2. Confira `git status` e `git branch --show-current`. Use uma branch própria para o redesign e preserve alterações dos colegas.
3. Extraia este ZIP na raiz de `zeladoria-urbana`.
4. Execute `./.venv/Scripts/python.exe aplicar_redesign.py`.
5. Execute `./.venv/Scripts/python.exe -m unittest discover -s tests -v`.
6. Execute `./.venv/Scripts/python.exe app.py` e abra `http://127.0.0.1:5000/prototipo`. Use Ctrl+F5.

O instalador acrescenta apenas dois links em `templates/index.html`. O backup da versão anterior fica na pasta acima do projeto, chamado `zeladoria-urbana-index-antes-redesign.bak` (o prefixo depende do nome da pasta). A execução é idempotente. Não copie esse backup para o Git. O CSS novo incorpora a camada visual anterior, de modo que funciona mesmo se você não tiver aplicado aquela atualização.

## Teste manual com dados fictícios

- Entre como cidadão, crie ocorrência no App. Vá ao Site > Solicitações e confira que o mesmo registro aparece. Teste filtros, acompanhamento e atualização.
- Entre como gestor. Confira os destaques do seletor superior e menu lateral. Abra uma ocorrência e selecione Resolvida. Cancele uma confirmação, depois confirme. Confira o novo status como cidadão.
- Passe o mouse por um botão; em tela touch mantenha o toque pressionado. O toque normal continua navegando.
- Confira a nova home, perfis, Sobre e moldura do mapa. O mapa e os filtros de marcadores são ilustrativos enquanto a integração real não for concluída.
- Com uma consulta aberta, pare o Flask e tente atualizar. A página exibe mensagem amigável e botão Tentar novamente. Reinicie o Flask e tente de novo.
- Os dados de conta são compartilhados pelas interfaces através da API real; em dispositivos físicos diferentes é necessário que ambos tenham acesso ao mesmo servidor. Não exponha a aplicação de desenvolvimento publicamente.

## Publicar, depois de validar

`git add aplicar_redesign.py static/zeladoria-ux.css static/zeladoria-ux.js templates/index.html REDESIGN.md`

`git diff --cached --name-only`

`git commit -m "feat: redesign de interface e melhorias de UX"`

`git push -u origin feature/redesign-ux`

Abra um PR de `feature/redesign-ux` para `backend-flask`, não `main`. Se as outras branches já alteraram o HTML, revise os merges e os pontos de integração; a camada atua em elementos da versão atual e deve ser retestada após essas contribuições.

## Limitações

Mapa real, upload de fotos e aprimoramentos específicos de relatórios permanecem com os colegas. O redesign foi testado no Chromium com respostas simuladas da API, incluindo falha e recuperação de conexão; o teste com a API Flask/SQLite real deve ser realizado no laboratório. Não há necessidade de novas bibliotecas externas nem de recriar o banco.
