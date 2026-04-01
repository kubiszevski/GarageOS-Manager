# Gestão de Clientes
**Tags:** #funcionalidade #clientes

Módulo responsável pelo cadastro de clientes e frotas (veículos).

## Regras de Negócio e Tratamento
- **Documentos Flexíveis:** Permite cadastrar clientes sem CPF/CNPJ (salvando como `NULL` no banco para não ferir a constraint `UNIQUE`).
- **Recuperação de Zeros:** O banco pode cortar zeros à esquerda (ex: `012...`). O Python aplica a função `.zfill(11)` ou `.zfill(14)` ao puxar os dados para exibição.
- **Proteção Relacional:** Um cliente não pode ser excluído se tiver veículos ou OS vinculadas (regra definida em [[Estrutura do Banco de Dados]]).