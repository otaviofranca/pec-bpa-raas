# Documentação

Mapa de todos os documentos do projeto. Comece pelo [README](../README.md) da raiz.

A [wiki do projeto](../wiki/README.md) conta a história, explica o contexto do SUS e ensina a instalar, usar, manter e estender o sistema, com tutoriais, FAQ, glossário e capturas de tela. Ela resume e liga os documentos desta pasta, que são a fonte da verdade: em caso de divergência, valem os documentos de `docs/`.

## Para quem usa o sistema

| Para | Documento |
|---|---|
| Gerar a produção do mês, corrigir glosas e ler o relatório | [operacao/uso.md](operacao/uso.md) |
| Configurar uma unidade | [operacao/configuracao.md](operacao/configuracao.md) |
| Trocar o banco simulado pelo PEC real | [operacao/verificar_banco_real.md](operacao/verificar_banco_real.md) |
| Testar a importação no BPA-Mag e no RAAS3 | [operacao/teste_importacao.md](operacao/teste_importacao.md) |
| Saber o que falta confirmar com a FMS | [pendencias_fms.md](pendencias_fms.md) |

## Para quem acompanha o projeto

| Para | Documento |
|---|---|
| Situação atual, próximos passos e diário | [situacao.md](situacao.md) |
| Decisões tomadas, com data e onde estão no código | [decisoes.md](decisoes.md) |
| O que o sistema deve fazer | [requisitos.md](requisitos.md) |
| Mudanças por versão | [../CHANGELOG.md](../CHANGELOG.md) |

## Para quem desenvolve

| Para | Documento |
|---|---|
| Como o sistema é organizado | [arquitetura.md](arquitetura.md) |
| Ambiente, testes, fluxo de trabalho e estilo | [../CONTRIBUTING.md](../CONTRIBUTING.md) |
| Regras de LGPD e proteções | [../SECURITY.md](../SECURITY.md) |
| Regras para o Claude Code | [../CLAUDE.md](../CLAUDE.md) |
| Banco fictício de teste | [operacao/banco_simulado.md](operacao/banco_simulado.md) |

## Especificação

| Documento | Conteúdo |
|---|---|
| [especificacao/layout_bpa.md](especificacao/layout_bpa.md), [layout_raas.md](especificacao/layout_raas.md) | Layouts oficiais, posição a posição (origem dos YAML de `layouts/`) |
| [especificacao/mapeamento_bpa.md](especificacao/mapeamento_bpa.md), [mapeamento_raas.md](especificacao/mapeamento_raas.md) | De onde vem cada campo, com o status de cada fonte |
| [especificacao/procedimentos_caps.md](especificacao/procedimentos_caps.md) | Procedimentos de saúde mental e instrumento de envio (gerado do SIGTAP) |
| [oficiais/](oficiais/) | PDFs oficiais do DATASUS (layouts do BPA e da RAAS, notas do RAAS3) e o texto extraído deles |

## Histórico

Documentos de referência que não mudam mais:

| Documento | Conteúdo |
|---|---|
| [historico/prompt_original.md](historico/prompt_original.md) | Texto com que o projeto começou, em 09/11/2026 |
| [historico/analise_referencia_real.md](historico/analise_referencia_real.md) | Análise estrutural dos arquivos reais de 2020/2021 e divergências com os layouts |
| [historico/inventario_esus_mapeamento.md](historico/inventario_esus_mapeamento.md) | Inventário do mapa `esus-mapeamento-sql` usado nas consultas |

## Convenções

- Tudo em português; datas no formato DD/MM/AAAA.
- Caminhos de código citados como `core/...`, `sql/...` ou `raas/...` são relativos a `src/pec_bpa_raas/`.
- **Documentos vivos**, atualizados a cada mudança: [situacao.md](situacao.md), [decisoes.md](decisoes.md), [pendencias_fms.md](pendencias_fms.md) e o [CHANGELOG](../CHANGELOG.md).
- **Documentos gerados**, que não se editam à mão: [especificacao/procedimentos_caps.md](especificacao/procedimentos_caps.md) (`tools/gera_doc_procedimentos.py`). Os YAML de `src/pec_bpa_raas/layouts/` são gerados das tabelas de `especificacao/layout_*.md` (`tools/gera_specs.py`).
- Nenhum documento contém dado de paciente; análises de arquivos reais trazem só estrutura e contagens.
- Dicionário de dados para a chefia, fora do repositório: documento no Claude Docs (D72).
