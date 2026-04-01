# Visão Geral e Objetivos
**Tags:** #projeto #escopo

## Objetivo do Sistema
Automatizar e centralizar a gestão operacional e financeira da GarageOS Manager. O sistema visa eliminar o uso de papel, rastrear peças em baixo estoque de forma dinâmica, calcular automaticamente valores de serviços e gerar documentos profissionais (PDFs).

## Escopo e Realidade do Cliente
O projeto foi desenhado para a realidade de uma oficina mecânica/elétrica:
- **Offline-First:** Funciona 100% sem internet (banco local), essencial para o ambiente de oficina.
- **Prevenção de Erros:** Interface que bloqueia ações destrutivas (ex: deletar clientes com histórico).
- **Rápido e Direto:** Focado em poucos cliques. Emissão de OS e busca de clientes devem ser quase instantâneas.

> [!info] Integração Externa
> A única dependência de internet é o envio de cobranças, que gera um link direto para o WhatsApp Web.