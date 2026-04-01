# Instalação e Execução
**Tags:** #setup #dev

Guia para executar o código fonte em modo de desenvolvimento.

## Pré-requisitos
- Python 3.x instalado e na variável PATH.

## Passos
1. Clone o repositório ou extraia os arquivos.
2. Abra o terminal na raiz do projeto.
3. Crie e ative o ambiente virtual:
```bash
python -m venv venv
venv\Scripts\activate
```
4. Instale as dependências:
```bash
pip install pillow fpdf pyinstaller
```
5. Execute o sistema:
```bash
python dashboard.py
```

> [!info] Banco de Dados Automático
> Na primeira execução, se o `ims.db` não existir, o script `create_db.py` será chamado automaticamente para gerar as tabelas.