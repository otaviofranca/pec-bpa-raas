# CLAUDE.md

Instruções para o Claude Code neste repositório. Leia antes de qualquer tarefa. Mapa da documentação: [docs/README.md](docs/README.md).

## O projeto

Sistema em Python que lê a produção do PEC e-SUS APS (PostgreSQL, somente leitura) e gera os arquivos de exportação do DATASUS: **RAAS-PSI** (`AAxxxxxx.mmm` e protocolo, importados no RAAS3) e **BPA** (`PAxxxxxx.mmm` e `RELEXP.PRN`, importados no BPA-Mag). Unidade inicial: CAPS AD II de Teresina (`config/caps_ad.yml`); outras unidades entram só por configuração.

Situação atual e próximos passos: [docs/situacao.md](docs/situacao.md). Decisões do responsável: [docs/decisoes.md](docs/decisoes.md).

## Regras inegociáveis

1. **Os layouts oficiais são a fonte da verdade.** Estão em `docs/oficiais/` (PDF e texto extraído), transcritos em `docs/especificacao/layout_*.md`. Nunca invente posição, tamanho ou domínio de campo. Em caso de dúvida, pare e pergunte.
2. **Nunca invente tabelas ou colunas do PEC.** Campo exigido pelo layout que não existe no PEC é resolvido com configuração ou regra explícita aprovada, jamais com valor chutado. As consultas são SIMULADO até a confirmação no banco real ([verificar_banco_real.md](docs/operacao/verificar_banco_real.md)).
3. **Banco somente leitura.** Nada de INSERT/UPDATE/DELETE/DDL; credenciais só no `.env`, fora do Git. `tools/popula_banco_ficticio.py` é o único script que grava, e só no banco simulado: **nunca** rode no banco real.
4. **LGPD.** Dados reais de pacientes (banco, arquivos de produção, `saida/`, `referencia_real/`, `dados/cnes/`, `dados/complementos/`) **nunca** vão para o Git, logs, mensagens de erro ou esta conversa. Não imprima conteúdo de linha de arquivo real: analise só a estrutura. Testes só com dados fictícios; não rode `pytest -l`. Arquivos reais fora do projeto (`Downloads\arquivos produção\`, exportações do RAAS3): só estrutura, nunca copiar para o projeto. Não cole dados reais no chat; descreva a estrutura. Regras completas: [SECURITY.md](SECURITY.md).
5. **Não gerar arquivo quando houver erro bloqueante.** Validar tudo antes; relatório por registro com ID técnico, sem dado pessoal.
6. Trabalhe em **etapas pequenas**, rode os testes a cada etapa e mostre o que fez antes de seguir para a próxima.

## Como trabalhar

- Português nas mensagens, comentários e documentação.
- Python 3.11+, `psycopg`, `pyyaml`, `pytest`. Sem frameworks pesados. Código simples e legível; funções pequenas. Caminhos sempre por `pec_bpa_raas.caminhos`.
- Antes de cada etapa, diga em 3 a 5 linhas o que vai fazer. Ao final, o que mudou e o que falta.
- Se algo exigir decisão do responsável (por exemplo, qual procedimento vai em BPA-C ou BPA-I, ou que valor usar para campo ausente no PEC), **pergunte** em vez de assumir, e registre a resposta em `docs/decisoes.md`.
- Não altere arquivo gerado para contornar erro do BPA-Mag ou do RAAS3, nem mexa nas bases deles. Não reproduza o código interno que eles gravam nas posições reservadas. Não use os endpoints internos do site do CNES.
- **Commit e push só quando o responsável pedir**, num ramo com pull request ([fluxo](CONTRIBUTING.md#fluxo-de-trabalho)). **Sem coautoria do assistente:** nada de linha `Co-Authored-By` nos commits nem de "Generated with" nos pull requests (D06). Antes de enviar, `python tools/verifica_seguranca.py --todos` precisa sair limpo (o gancho de commit confere o que foi preparado).

## Comandos

| Para | Comando |
|---|---|
| Instalar ou atualizar o ambiente | `Instalar sistema.bat` (desenvolvimento: [CONTRIBUTING.md](CONTRIBUTING.md#ambiente)) |
| Ver os comandos do sistema | `.venv\Scripts\python -m pec_bpa_raas --help` |
| Testes | `.venv\Scripts\python -m pytest` |
| Lint | `.venv\Scripts\ruff check src tests tools` |
| Segurança (LGPD) | `.venv\Scripts\python tools\verifica_seguranca.py --todos` |
| Banco simulado (porta 55432; some entre sessões) | [docs/operacao/banco_simulado.md](docs/operacao/banco_simulado.md) |

## Mapa rápido

- `src/pec_bpa_raas/`: `core/` (layout, validação, relatório, banco, SIGTAP, CNES, BDSIA, glosas), `raas/`, `bpa/`, `interface/` (tela), `ferramentas/`, `sql/` (uma consulta por arquivo), `layouts/` (YAML gerado). Detalhes: [docs/arquitetura.md](docs/arquitetura.md).
- `config/` (unidades), `dados/` (SIGTAP e BDSIA versionados; `cnes/` e `complementos/` fora do Git), `saida/` e `referencia_real/` (fora do Git), `tests/`, `tools/`, `db_simulado/`, `docs/`.
- `wiki/`: wiki do projeto (história, contexto do SUS, tutoriais, FAQ). Explica e resume; em divergência, vale `docs/`. Índice e ordem da navegação em `wiki/_Sidebar.md`.

## Ao fim de cada sessão

- Atualize [docs/situacao.md](docs/situacao.md): quadro "Agora" e uma entrada no diário.
- Decisão nova ou alterada: [docs/decisoes.md](docs/decisoes.md). Pergunta à FMS: [docs/pendencias_fms.md](docs/pendencias_fms.md). Mudança visível: [CHANGELOG.md](CHANGELOG.md), em "Não lançado".
- Se uma regra de preenchimento mudar, avise que o dicionário de dados no Claude Docs também precisa ser atualizado (D72).
- Se a mudança afetar o que a wiki descreve, atualize a página em `wiki/`; se criou, renomeou ou mudou o título de uma página, rode `python tools/gera_navegacao_wiki.py`. Capturas de tela só com o banco simulado.
