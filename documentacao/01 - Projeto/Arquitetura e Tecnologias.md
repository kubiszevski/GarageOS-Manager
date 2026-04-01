# Arquitetura e Tecnologias
**Tags:** #arquitetura #stack

## Stack Tecnológica
- **Linguagem:** Python 3
- **GUI:** Tkinter / ttk (Interface nativa do Python, leve e rápida).
- **Banco de Dados:** SQLite3 (Embarcado, sem necessidade de servidor externo).
- **PDFs:** FPDF
- **Imagens:** Pillow (PIL)
- **Deploy:** PyInstaller

## Padrão de Arquitetura
O sistema utiliza o padrão **Smart UI** integrado com **Clean Code**.
- As regras de negócio e a interface coexistem nos módulos (ex: `service_order.py`), mas com separação clara de responsabilidades (queries parametrizadas isoladas das funções de desenho de tela).
- **Concorrência:** A interface principal roda na *Main Thread*. O [[Dashboard Analítico]] utiliza *Worker Threads* assíncronas (`.after()`) para atualizar gráficos sem congelar a tela principal.