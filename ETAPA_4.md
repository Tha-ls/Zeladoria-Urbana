# Etapa 4 — Integração do protótipo

Extraia esta atualização na raiz do projeto. Ela substitui somente `templates/index.html` e acrescenta este arquivo. Não altera `zeladoria.db`, dependências, modelos ou rotas da versão 0.2.

Execute `python app.py` com o ambiente virtual ativo e abra http://127.0.0.1:5000/prototipo (não abra o HTML isoladamente).

## Validação manual
1. Crie um cidadão com e-mail fictício e senha exclusiva de ao menos 8 caracteres.
2. Abra uma ocorrência, copie o protocolo e saia da conta.
3. Clique em Gestor e entre com a conta criada por `criar_gestor.py`.
4. Abra Solicitações, selecione a ocorrência, altere status/prioridade e salve.
5. Saia, entre novamente como cidadão e confira o histórico. A consulta pública no Site por protocolo exibe apenas categoria, status e data.
6. Reinicie o Flask e confira os registros novamente.

## Escopo
- Cadastro/login JWT, perfil, ocorrências, consulta por protocolo, histórico, gestão, dashboard e relatório por categoria usam a API.
- Sessão em memória: recarregar a página exige login novamente. Não use senhas pessoais em laboratório.
- Visitantes devem guardar o protocolo; lista local de visitantes dura só enquanto a página está aberta.
- Mapa, localização de exemplo e SEI continuam ilustrativos; upload de foto e notificações por e-mail não foram implementados (campos desativados). Notificações na tela mostram status atual, não push.
- CRUD completo permanece no Swagger; telas de administração de usuários, categorias e secretarias e edição/exclusão pelo cidadão não estão implementadas no HTML.
- A imagem externa do banner foi substituída por fundo em gradiente para funcionar offline.
- Teste de navegador executado com API simulada (cadastro, login, envio, histórico, gestão, atualização e consulta pública); integração real precisa ser validada no computador do grupo.
