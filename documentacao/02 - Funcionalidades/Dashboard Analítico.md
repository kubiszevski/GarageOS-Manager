# Dashboard Analítico
**Tags:** #funcionalidade #ui

O cérebro da aplicação e a primeira tela vista pelo usuário (`dashboard.py`).

## Recursos Principais
1. **Cards em Tempo Real:** Total de clientes, peças, OS pendentes e OS emitidas.
2. **Alerta Dinâmico de Estoque:** Integra-se com o [[Controle de Estoque]]. Se uma peça atinge o `min_stock`, um alerta amarelo é disparado na tela.
3. **Tabela de Acesso Rápido:** Mostra as últimas 10 Ordens de Serviço cadastradas. Um duplo clique abre a OS em modo de edição.
4. **Busca Focada:** A barra superior pesquisa *exclusivamente* pelo ID da OS, garantindo precisão absoluta.

> [!warning] Gerenciamento de Janelas
> Para evitar dessincronização no banco (ex: editar o mesmo produto em duas telas), o Dashboard gerencia ativamente os `Toplevels`, permitindo apenas 1 tela filha aberta por vez.