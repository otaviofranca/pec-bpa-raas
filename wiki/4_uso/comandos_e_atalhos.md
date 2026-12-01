# Atalhos e comandos

## Atalhos do Windows

| Atalho | O que faz |
|---|---|
| `Instalar sistema.bat` | Cria o ambiente `.venv`, instala as dependências com versões fixas, instala o sistema e ativa o gancho de commit. Pode rodar de novo a qualquer momento |
| `Abrir sistema.bat` | Confere a instalação e abre a tela, sem janela de terminal (`pythonw`) |

## Comandos do sistema

Sempre na pasta do projeto, com o Python do ambiente: `.venv\Scripts\python -m pec_bpa_raas <comando>`. Cada comando tem a própria ajuda: `--help`.

| Comando | Opções | O que faz |
|---|---|---|
| (nenhum) ou `--help` | — | Lista os comandos |
| `--version` | — | Mostra a versão |
| `tela` | `--sem-janela` | Abre a tela; com a opção, só mostra o endereço, para testes |
| `raas` | `--unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera a RAAS-PSI |
| `bpa` | `--unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera o BPA (BPA-C e BPA-I) |
| `cnes` | `--unidade U --competencia AAAAMM` | Atualiza a base do CNES da unidade |
| `sigtap` | `[--competencia AAAAMM]` | Baixa a Tabela Unificada do SIGTAP; sem a opção, a mais recente |
| `diagnostico` | `--unidade U --competencia AAAAMM` | Mostra onde o PEC grava os procedimentos do mês, só com códigos e contagens |

- `--unidade` é o nome do arquivo de `config/` sem a extensão, por exemplo `caps_ad`.
- `--competencia` é o mês da produção, `AAAAMM`, por exemplo `202610`.
- `--validar-apenas` confere e grava só o relatório, sem gerar arquivo e sem mexer na pasta do mês.

### Códigos de saída

| Código | Quando |
|---|---|
| 0 | Tudo certo |
| 1 | Há erros bloqueantes: o arquivo não foi gerado |
| 2 | Comando desconhecido ou opção inválida |

Úteis para rotinas automáticas: um script pode parar se a validação terminar com 1.

## Comandos de desenvolvimento

| Para | Comando |
|---|---|
| Todos os testes | `.venv\Scripts\python -m pytest` |
| Com cobertura | `.venv\Scripts\python -m pytest --cov` |
| Só os que não precisam de banco | `.venv\Scripts\python -m pytest -m "not banco"` |
| Um arquivo de testes | `.venv\Scripts\python -m pytest tests\test_raas_regras.py` |
| Lint | `.venv\Scripts\ruff check src tests tools` |
| Corrigir a ordem dos imports | `.venv\Scripts\ruff check --fix src tests tools` |
| Segurança, todos os arquivos | `.venv\Scripts\python tools\verifica_seguranca.py --todos` |
| Segurança, só o que está preparado para o commit | `.venv\Scripts\python tools\verifica_seguranca.py` |
| Popular o banco simulado | `.venv\Scripts\python tools\popula_banco_ficticio.py` |
| Cenário de importação | `.venv\Scripts\python tools\popula_banco_ficticio.py --importacao caps_ad` |
| Regenerar as especificações dos layouts | `.venv\Scripts\python tools\gera_specs.py` |
| Regenerar a lista de procedimentos | `.venv\Scripts\python tools\gera_doc_procedimentos.py` |
| Regenerar o esquema do banco simulado | `.venv\Scripts\python tools\gera_schema_simulado.py` |
| Inspecionar a estrutura do banco real | `.venv\Scripts\python tools\inspeciona_banco.py` |
| Atualizar a navegação da wiki | `.venv\Scripts\python tools\gera_navegacao_wiki.py` |

> **Nunca** rode `pytest -l` com `referencia_real/` presente: mostraria valores dos arquivos reais. **Nunca** rode o populador no banco real.

## Banco simulado

| Para | Comando |
|---|---|
| Subir com Docker | `docker compose -f db_simulado/docker-compose.yml up -d` |
| Parar | `docker compose -f db_simulado/docker-compose.yml stop` |
| Apagar e recomeçar | `docker compose -f db_simulado/docker-compose.yml down -v` |
| Sem Docker | Receita do `pgserver` em [banco_simulado.md](../../docs/operacao/banco_simulado.md) |

## Git

| Para | Comando |
|---|---|
| Criar um ramo | `git switch -c tipo/descricao` (por exemplo, `correcao/folhas-bpa`) |
| Ativar o gancho de commit | `git config core.hooksPath .githooks` |
| Tirar um arquivo do commit | `git restore --staged <arquivo>` |
| Ver o histórico | `git log --oneline` |

Fluxo completo em [Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md).

## Leia também

- [Exemplos de uso](exemplos_de_uso.md)
- [Testes automatizados](../7_desenvolvimento/testes_automatizados.md)
- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Exemplos de uso](exemplos_de_uso.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Relatório de validação →](relatorio_de_validacao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
