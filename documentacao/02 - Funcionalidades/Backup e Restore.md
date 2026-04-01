# Backup e Restore
**Tags:** #funcionalidade #segurança #banco-de-dados

Módulo crítico para a segurança da oficina (`backup_restore.py`).

## Exportação
- **DB:** Cópia bruta do `ims.db`.
- **CSV:** Tabelas exportadas em `utf-8-sig` (suporte a acentos no Excel).

## Importação Blindada
A importação via CSV utiliza lógicas de nível empresarial:
- **UPSERT:** Usa `ON CONFLICT DO UPDATE` no SQLite. Se a peça já existe, apenas atualiza. Se não, insere.
- **Rollback de Segurança:** O bloco de inserção está atrelado a um `try/except`. Se houver erro de integridade (ex: CSV adulterado), o `success_count` vai a zero e o banco rejeita toda a operação.

> [!success] Respiro do Banco
> Após um import bem sucedido, o sistema usa `after(500)` para dar meio segundo de respiro antes de atualizar o [[Dashboard Analítico]], evitando o erro `Database is locked`.