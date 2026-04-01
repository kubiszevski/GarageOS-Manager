# Narrativa de Desenvolvimento
**Tags:** #projeto #história #portfólio

Abaixo está o registro cronológico de como desenvolvemos o ERP GarageOS Manager, detalhando sua evolução de um conceito base para uma aplicação desktop blindada e pronta para produção.

---

## 1. A Fundação: Transformando a Base
O projeto começou com o objetivo de transformar um sistema base genérico (originalmente do GitHub) em um Enterprise Resource Planning (ERP) altamente especializado e *offline-first*, feito sob medida para a **GarageOS Manager**.

**Principais Decisões Arquiteturais (veja [[Arquitetura e Tecnologias]]):**
* **Offline-First:** Escolhemos um banco de dados local `SQLite3` para garantir que a oficina pudesse operar sem depender de internet.
* **Interface Desktop:** Utilizamos o `Tkinter` do Python para uma interface rápida e responsiva, fortemente estilizada para um visual moderno.
* **Geração de Documentos:** Integramos a biblioteca `FPDF` para o requisito crítico de gerar Ordens de Serviço físicas e imprimíveis.
* **Integridade Relacional:** Arquitetamos o banco de dados com restrições estritas de Chave Estrangeira (`ON DELETE RESTRICT` e `CASCADE`) para evitar registros órfãos (veja [[Estrutura do Banco de Dados]]).

## 2. Desenvolvimento de Funcionalidades e Refinamento
À medida que construímos os módulos centrais, focamos pesadamente nos cenários reais do dia a dia da oficina.

* **Gestão Inteligente de Estoque:** Desenhamos o sistema para diferenciar "Peças" físicas de "Serviços" (mão de obra). Peças disparam baixas de estoque e alertas amarelos no [[Dashboard Analítico]], enquanto serviços ignoram essas checagens.
* **O Fallback do "Cliente Fantasma":** Cedo no desenvolvimento, identificamos um risco crítico. Se um usuário deletasse um cliente à força do banco de dados, abrir uma OS antiga daquele cliente causaria um crash fatal (`NoneType`). 
	* *Solução:* Implementamos uma proteção na tela de [[Ordem de Serviço (OS)]]. Se um cliente some, o sistema atribui dinamicamente o nome `"CLIENTE EXCLUÍDO DO SISTEMA"` e abre a OS em modo leitura, preservando o histórico financeiro.
* **Integração com WhatsApp:** Para modernizar a comunicação, adicionamos a geração de links diretos para o WhatsApp Web, pré-preenchidos com o total da OS e dados de cobrança.

## 3. Preparação do Banco de Dados (Seed Data)
Para testar a interface e os cálculos de forma eficaz, o sistema precisava de dados realistas. Criamos um script de inicialização robusto (`create_db.py`).
* **Dados de Teste:** Populamos o banco com um inventário elétrico automotivo real — de lâmpadas H4 e relés a baterias Bosch/Moura — junto com clientes, veículos e Ordens de Serviço simuladas.
* **Correção de Incompatibilidades:** Durante esta fase, detectamos e resolvemos uma inversão de colunas (`quantity` vs `unit_price`) na inserção de dados falsos, garantindo que as métricas financeiras do Dashboard fossem precisas logo na primeira execução.

## 4. Testes Destrutivos e Quality Assurance (QA)
Antes de considerar o sistema pronto para produção, mudamos para uma rigorosa fase de testes. Elaboramos um plano exaustivo de 15 pontos projetado para "quebrar" o sistema (veja [[Relatório de Testes (QA)]]).
* **Resiliência do Banco:** Tentativas de corromper o banco ou deletar clientes ativos foram bloqueadas com sucesso pelas nossas travas do SQLite.
* **Validação de Rollback de CSV:** Tentativas de importar arquivos CSV malformados dispararam nosso *fallback* de "Erro de Estrutura", provando que nossos *rollbacks* de transação via `try/except` protegiam o banco perfeitamente (veja [[Backup e Restore]]).
* **Tratamento de Concorrência:** Confirmamos que a interface lidava bem com "cliques spam", utilizando modais para absorver ações duplicadas do usuário.

## 5. Documentação e Controle de Versão
Com um sistema estável, priorizamos a documentação profissional e a preparação para o *deploy*.
* **Cofre Obsidian:** Estruturamos uma wiki modular, separando a arquitetura, decisões técnicas (como a correção do lag de renderização do Tkinter) e guias operacionais em notas interligadas.
* **Inicialização do Git:** Configuramos um repositório privado no GitHub para proteger o código proprietário. Criamos um `.gitignore` rigoroso para excluir o banco de dados e PDFs (protegendo dados reais), e geramos um `requirements.txt` para garantir a reprodutibilidade do ambiente.

## 6. Análise Estática e Blindagem Final
Na fase final, submetemos o código a um relatório profundo de análise estática, que revelou riscos arquiteturais latentes que os testes manuais não pegaram:
* **A Fronteira Transacional do PDF:** A análise descobriu que a dedução de estoque estava sendo comitada no banco *antes* da geração do PDF ser confirmada.
	* *Decisão:* Se o PDF falhasse (ex: arquivo bloqueado pelo Adobe Reader), a oficina perderia o estoque sem ter um recibo gerado.
* **Pivô Imediato:** Priorizamos essa correção instantaneamente. Reescrevemos a lógica transacional da OS para garantir que o *commit* no banco de dados e a geração do PDF fossem totalmente atômicos — ou seja, se um falhar, toda a transação sofre *rollback*, garantindo integridade financeira e de inventário absoluta para a oficina.