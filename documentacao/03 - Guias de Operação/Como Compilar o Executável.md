# Como Compilar o Executável (.exe)
**Tags:** #deploy #pyinstaller

Passo a passo para gerar a versão de produção (entregável) para a máquina do cliente no Windows.

## Comando de Build
No terminal, com o `venv` ativado, execute:
```bash
pyinstaller --name "AutoEletricaLoose" --windowed --noconsole --icon="images/logo.png" dashboard.py
```
* `--windowed` / `--noconsole`: Impede que o prompt de comando preto abra junto com o sistema.

## ⚠️ Passo Pós-Build Obrigatório
O PyInstaller não copia a pasta de imagens estáticas por padrão neste setup.
1. Navegue até a pasta `dist/AutoEletricaLoose/` recém criada.
2. Copie a pasta original `images/` da raiz do seu projeto.
3. Cole dentro do diretório gerado, ao lado do arquivo `AutoEletricaLoose.exe`.