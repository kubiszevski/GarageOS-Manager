# Estrutura do Banco de Dados
**Tags:** #banco-de-dados #sqlite

Banco relacional local em SQLite (`ims.db`). Pragma `foreign_keys = ON` está ativado.

## Tabelas Principais
- `client`: Cadastro base. Campo `cpf_cnpj` é UNIQUE.
- `vehicle`: Frota. FK `client_id` (`ON DELETE RESTRICT`).
- `product`: Peças e Mão de Obra. FKs de `category` e `supplier` (`ON DELETE SET NULL`). Contém a coluna crucial `min_stock`.
- `service_order`: Cabeçalho da OS. FKs de `client` e `vehicle` (`ON DELETE RESTRICT`).
- `order_item`: Os itens da OS. FK de `order_id` (`ON DELETE CASCADE`) e `product_id` (`ON DELETE RESTRICT`).

## Índices de Otimização (Indexes)
Criados no `create_db.py` para buscas rápidas com milhares de registros:
- `idx_client_name`
- `idx_vehicle_plate`
- `idx_product_name`