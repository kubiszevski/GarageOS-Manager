# 📦 Controle de Estoque

**Tags:** \#funcionalidade \#estoque \#data-integrity

Este módulo gerencia a inteligência de inventário do **GarageOS-Manager**, permitindo a coexistência de itens tangíveis (Peças) e intangíveis (Serviços) no banco de dados.

-----

## 🛠️ Lógica de Tipagem de Produtos

O sistema utiliza uma condicional lógica para tratar a natureza distinta dos itens cadastrados:

| Atributo | Peça (Tangível) | Serviço (Intangível) |
| :--- | :--- | :--- |
| **Estoque** | Decrementa na venda | Valor fixo/infinito (`9999`) |
| **Fornecedor** | Obrigatório (Vínculo FK) | Nulo/Opcional |
| **Unidade** | UN, L, MT, KG | SV (Serviço) |
| **Gatilho de Alerta** | Ativo via `min_stock` | Desativado |

> [\!INFO]
> A interface detecta o `type` do item em tempo real. Ao selecionar "Serviço", os campos de fornecedor e quantidade mínima são desabilitados, garantindo a **integridade dos dados** e evitando entradas inconsistentes.

-----

## 📉 Inteligência de Estoque Mínimo (`min_stock`)

O sistema atua de forma proativa para evitar a ruptura de estoque. A lógica de alerta segue a seguinte expressão matemática:

$$Status = \begin{cases} \text{Crítico} & \text{se } Qty \leq MinStock \\ \text{Normal} & \text{se } Qty > MinStock \end{cases}$$

### Fluxo de Validação

```mermaid
graph TD
    A[Venda/OS Realizada] --> B{Tipo == Peça?}
    B -- Sim --> C[Subtrair Qty no SQLite]
    C --> D{Qty <= min_stock?}
    D -- Sim --> E[🚩 Sinalizar no Dashboard]
    D -- Não --> F[Manter Status OK]
    B -- Não --> G[Registrar na OS sem baixar estoque]
```

-----

## 🗄️ Detalhes de Engenharia (Back-end)

  * **Persistência:** Tabela `product` com chaves estrangeiras para `category` e `supplier`.
  * **Performance:** Índice `idx_product_name` aplicado para garantir buscas de alta performance (O(log n)) em inventários extensos.
  * **Segurança de Dados:** Implementação de `ON DELETE RESTRICT` para impedir a exclusão de produtos que possuam histórico vinculado a Ordens de Serviço.

-----

[⬅️ Voltar para o Índice Principal](https://www.google.com/search?q=../00%2520-%2520MOC%2520\(%C3%8Dndice%2520Principal\).md)