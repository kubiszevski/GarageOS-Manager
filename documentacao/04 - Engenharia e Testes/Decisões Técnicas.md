# Decisões Técnicas e Workarounds
**Tags:** #engenharia #arquitetura #soluções

Documentação de problemas enfrentados e como foram resolvidos no código.

## 1. O Bug de Performance do Tkinter (`update_idletasks`)
No histórico de OS, ao carregar 50 cartões simultaneamente, a tela engasgava.
* **A Causa:** O método `card.update_idletasks()` estava dentro do loop `for`, forçando a engine a redesenhar a geometria da janela a cada cartão gerado.
* **A Solução:** O comando foi movido para fora do loop. O Tkinter agora calcula as 50 views na memória RAM e as desenha de uma só vez (Instantâneo).

## 2. Busca Agnóstica de Acentos
O SQLite nativo falha ao usar `LIKE '%Joao%'` para buscar "João".
* **A Solução:** A filtragem inteligente foi jogada para o Python. O banco traz todos os registros e o método `load_cards` usa a função `normalize()` do `config.py` para comparar os termos ignorando acentos diretamente na RAM.

## 3. O Problema do Cliente Fantasma
Se um cliente fosse deletado na força bruta pelo DB Browser (quebrando as FKs), carregar uma OS antiga dele travava o programa com `NoneType Error`.
* **A Solução:** Foi implementada uma trava no `service_order.py`. Se a query de cliente retornar `None`, o nome do cliente na interface vira `"CLIENTE EXCLUÍDO DO SISTEMA"` e um aviso de "modo de leitura" é emitido, salvando a aplicação do crash.