# Ordem de Serviço (OS)
**Tags:** #funcionalidade #os #vendas #pdf

O coração financeiro do sistema (`service_order.py`).

## Fluxo da OS
1. Seleção relacional: A combobox de veículos só exibe carros vinculados ao cliente escolhido.
2. Carrinho de Compras: Valida quantidades e impede estoque negativo ou decimal.
3. Totais: Calcula `(Subtotal - Desconto + Impostos + Taxas) = Valor Líquido`.
4. **PDF:** Gera o documento via FPDF e salva em `OS_PDFs/`.

> [!danger] Lógica de Baixa de Estoque
> A baixa no banco ocorre **no momento do clique em Salvar**. Se o usuário editar uma OS antiga para adicionar um item, o sistema devolve todas as peças originais para o estoque, limpa as tabelas relacionais daquela OS e grava a nova estrutura do zero.

## Proteção "Cliente Fantasma"
Detalhes de como o sistema evita crashs em OS antigas estão descritos em [[Decisões Técnicas]].