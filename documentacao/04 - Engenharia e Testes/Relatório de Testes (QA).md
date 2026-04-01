# Relatório de Testes (QA)
**Tags:** #qa #testes

Resumo da bateria de testes destrutivos e operacionais aprovados na V1 de Produção.

## 🟢 Testes Aprovados (Destaques)
- **Trava do CSV Adulterado:** Importações com colunas quebradas ou `;` injetado foram rejeitadas pelo sistema, acionando a tela de *Erro de Estrutura* e protegendo o banco.
- **Fechamento de Janela no meio da Transação:** Com o uso de queries atômicas, fechar a tela na hora de salvar não corrompe o estoque ou as tabelas relacionais.
- **Proteção do Banco (Lock):** O SQLite rejeitou via `foreign key constraint failed` tentativas externas de deletar clientes com OS vinculada via software DB Browser.
- **Condição de Corrida (Spam Click):** A presença de modais de confirmação na ação de salvar mitigou totalmente o risco do usuário gerar duas OS idênticas clicando muito rápido no botão "Salvar".

## 🟡 Decisões de Negócio (Aceitas)
- **Desconto maior que o subtotal:** O sistema permite a OS fechar negativa (ex: `-50.00`). Aprovado para permitir geração de crédito para o cliente na regra de negócio da oficina.
- **Limite Massivo de Caracteres:** Não foram impostos bloqueios estritos de 255 chars no Tkinter por ser um ambiente desktop fechado de baixo risco de abuso intencional.