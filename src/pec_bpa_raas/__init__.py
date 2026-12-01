"""PEC → BPA e RAAS: gera os arquivos de produção do DATASUS a partir do PEC e-SUS APS.

Subpacotes:
- core: layout de largura fixa, validadores, relatório, banco, SIGTAP, CNES, BDSIA e glosas;
- bpa e raas: regras e geração de cada sistema;
- interface: tela local (servidor só em 127.0.0.1 e páginas);
- ferramentas: comandos auxiliares (CNES, SIGTAP, diagnóstico do banco).

Ponto de entrada: python -m pec_bpa_raas <comando>. Ver docs/arquitetura.md.
"""

__version__ = "0.4.0"
