# 🚗 GarageOS Manager - Sistema de Gestão (ERP)

![Python Version](https://img.shields.io/badge/python-3.x-blue.svg)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite3-green.svg)

**Status:** 🟢 Produção  
**Arquitetura:** Offline-First / Smart UI

---

## 📖 Sobre o Projeto
O **GarageOS Manager** é um sistema ERP focado no setor automotivo, desenvolvido para gerenciar o ciclo completo de ordens de serviço, controle de inventário e faturamento. O projeto nasceu da necessidade de digitalizar processos analógicos, garantindo integridade de dados e agilidade financeira.

* 📜 **História da criação:** Veja a [Narrativa de Desenvolvimento](documentacao/01%20-%20Projeto/Narrativa%20de%20Desenvolvimento.md)
* 🎯 **Regras de Negócio:** Veja [Visão Geral e Objetivos](documentacao/01%20-%20Projeto/Visão%20Geral%20e%20Objetivos.md)
* 🧠 **Stack e Design System:** Veja [Arquitetura e Tecnologias](documentacao/01%20-%20Projeto/Arquitetura%20e%20Tecnologias.md)

---

## 📊 Foco em Análise de Dados (Data Analyst Highlights)
Como o sistema gerencia transações financeiras e estoque, foram aplicadas técnicas de:
* **Integridade Referencial:** Modelagem SQL com chaves estrangeiras e gatilhos de segurança.
* **Validação de Dados:** Regex para CPFs, CNPJs e placas de veículos, evitando "garbage in, garbage out".
* **Visualização:** Dashboard analítico com métricas de faturamento e alertas automáticos de reposição (estoque mínimo).

---

## ✨ Funcionalidades (Módulos)
* 📈 [Dashboard Analítico](documentacao/02%20-%20Funcionalidades/Dashboard%20Analítico.md) - Métricas e alertas.
* 👥 [Gestão de Clientes](documentacao/02%20-%20Funcionalidades/Gestão%20de%20Clientes.md) - Vínculo de frotas.
* 📦 [Controle de Estoque](documentacao/02%20-%20Funcionalidades/Controle%20de%20Estoque.md) - Gestão por tipo (Peça/Serviço).
* ⚙️ [Ordem de Serviço (OS)](documentacao/02%20-%20Funcionalidades/Ordem%20de%20Serviço%20(OS).md) - PDV e exportação em PDF.
* 🛡️ [Backup e Restore](documentacao/02%20-%20Funcionalidades/Backup%20e%20Restore.md) - Proteção de integridade.

---

## 🛠 Engenharia e QA
* 🗄️ [Estrutura do Banco de Dados](documentacao/04%20-%20Engenharia%20e%20Testes/Estrutura%20do%20Banco%20de%20Dados.md)
* 💡 [Decisões Técnicas e Workarounds](documentacao/04%20-%20Engenharia%20e%20Testes/Decisões%20Técnicas.md)
* 🧪 [Relatório de Testes (QA)](documentacao/04%20-%20Engenharia%20e%20Testes/Relatório%20de%20Testes%20(QA).md)

---

## ⚙️ Operação
* **Execução:** Siga o guia de [Instalação e Execução](documentacao/03%20-%20Guias%20de%20Operação/Instalação%20e%20Execução.md).
* **Build:** Siga o [Guia de Compilação](documentacao/03%20-%20Guias%20de%20Operação/Como%20Compilar%20o%20Executável.md).

---

## 📄 Licença e Contato
Este projeto está sob a licença MIT. 
Desenvolvido por **Emmanuel** — [LinkedIn](SEU_LINK_AQUI) | [Email](SEU_EMAIL_AQUI)